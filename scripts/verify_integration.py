"""Verificación de integración API, IA, PostGIS, SQS y Cognito en producción.

Solo ejecuta lecturas. Obtiene un token de Cognito con USER_PASSWORD_AUTH si se
entregan las variables SIGRIF_E2E_USER y SIGRIF_E2E_PASSWORD, o reutiliza
SIGRIF_TOKEN. Guarda un JSON con estados, conteos y latencias; nunca escribe el
token ni la contraseña.

Uso:
    SIGRIF_E2E_USER=... SIGRIF_E2E_PASSWORD=... uv run python scripts/verify_integration.py
"""

from __future__ import annotations

import base64
import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

BASE_URL = os.getenv("SIGRIF_BASE_URL", "https://sigrif-valparaiso.duckdns.org").rstrip("/")
REGION = os.getenv("SIGRIF_COGNITO_REGION", "us-east-2")
POOL_ID = os.getenv("SIGRIF_COGNITO_POOL_ID", "us-east-2_rfZfTr0dl")
CLIENT_ID = os.getenv("SIGRIF_COGNITO_CLIENT_ID", "7d1mqes31pa7bos7ujtn2no1vf")
OUT = Path(
    os.getenv("SIGRIF_INTEGRATION_OUT", "docs/evidencias/pruebas/integration")
).resolve()
USER = os.getenv("SIGRIF_E2E_USER", "")
PASSWORD = os.getenv("SIGRIF_E2E_PASSWORD", "")


def _claims(token: str) -> dict[str, Any]:
    payload = token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))


def _cognito_token() -> dict[str, Any]:
    token = os.getenv("SIGRIF_TOKEN", "")
    if token:
        return {"access_token": token, "source": "SIGRIF_TOKEN"}
    if not USER or not PASSWORD:
        raise SystemExit("Define SIGRIF_TOKEN o SIGRIF_E2E_USER/SIGRIF_E2E_PASSWORD")
    response = httpx.post(
        f"https://cognito-idp.{REGION}.amazonaws.com/",
        headers={
            "Content-Type": "application/x-amz-json-1.1",
            "X-Amz-Target": "AWSCognitoIdentityProviderService.InitiateAuth",
        },
        json={
            "ClientId": CLIENT_ID,
            "AuthFlow": "USER_PASSWORD_AUTH",
            "AuthParameters": {"USERNAME": USER, "PASSWORD": PASSWORD},
        },
        timeout=30,
    )
    response.raise_for_status()
    result = response.json()["AuthenticationResult"]
    return {
        "access_token": result["AccessToken"],
        "expires_in": result.get("ExpiresIn"),
        "source": "USER_PASSWORD_AUTH",
    }


def _get(
    client: httpx.Client,
    path: str,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    started = time.perf_counter()
    response = client.get(path, headers=headers)
    latency = round((time.perf_counter() - started) * 1000, 2)
    item: dict[str, Any] = {
        "path": path,
        "status": response.status_code,
        "latency_ms": latency,
        "content_type": response.headers.get("content-type"),
    }
    try:
        item["body"] = response.json()
    except ValueError:
        item["body"] = response.text[:200]
    return item


def run() -> dict[str, Any]:
    OUT.mkdir(parents=True, exist_ok=True)
    auth = _cognito_token()
    headers = {"Authorization": f"Bearer {auth['access_token']}"}
    claims = _claims(auth["access_token"])
    result: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "base_url": BASE_URL,
        "cognito": {
            "region": REGION,
            "user_pool_id": POOL_ID,
            "client_id": CLIENT_ID,
            "auth_source": auth["source"],
            "token_use": claims.get("token_use"),
            "groups": claims.get("cognito:groups", []),
            "expires_in_seconds": auth.get("expires_in"),
        },
        "checks": {},
    }
    with httpx.Client(base_url=BASE_URL, timeout=40.0) as client:
        public = {
            "health": _get(client, "/health"),
            "version": _get(client, "/api/v1/version"),
            "status": _get(client, "/api/v1/status"),
            "zone_options": _get(client, "/api/v1/zones/options"),
            "cells": _get(client, "/api/v1/cells?limit=5"),
        }
        operator = {
            "services": _get(client, "/api/v1/ops/services", headers),
            "overview": _get(client, "/api/v1/ops/overview", headers),
            "drift": _get(client, "/api/v1/ops/drift", headers),
            "model": _get(client, "/api/v1/model", headers),
            "alerts": _get(client, "/api/v1/alerts/summary", headers),
            "notifications": _get(client, "/api/v1/notifications/summary", headers),
            "evaluations": _get(client, "/api/v1/evaluations?limit=5", headers),
        }
        jwks = _get(
            client,
            f"https://cognito-idp.{REGION}.amazonaws.com/{POOL_ID}/.well-known/jwks.json",
        )
    result["public"] = public
    result["operator"] = operator
    result["cognito"]["jwks_status"] = jwks["status"]
    result["cognito"]["jwks_keys"] = len(jwks["body"].get("keys", [])) if isinstance(jwks["body"], dict) else 0

    status_body = public["status"]["body"]
    services = operator["services"]["body"].get("services", [])
    overview = operator["overview"]["body"]
    option_count = (
        len(public["zone_options"]["body"])
        if isinstance(public["zone_options"]["body"], list)
        else None
    )
    zone_count = option_count
    check = {
        "health_ok": public["health"]["status"] == 200
        and public["health"]["body"].get("status") == "ok",
        "status_ok": public["status"]["status"] == 200,
        "api_postgis_zones_consistent": bool(
            zone_count is not None
            and option_count is not None
            and status_body.get("zones") == zone_count == option_count
        ),
        "ia_ok": any(
            service.get("key") == "ia" and service.get("status") == "ok" for service in services
        ),
        "postgis_ok": any(
            service.get("key") == "postgis" and service.get("status") == "ok"
            for service in services
        ),
        "sqs_ok": any(
            service.get("key") == "sqs" and service.get("status") == "ok" for service in services
        ),
        "cognito_token_ok": claims.get("token_use") == "access"
        and "operadores" in claims.get("cognito:groups", []),
        "cognito_jwks_ok": jwks["status"] == 200
        and isinstance(jwks["body"], dict)
        and bool(jwks["body"].get("keys")),
        "services_all_ok": bool(services) and all(service.get("status") == "ok" for service in services),
        "model_info_ok": operator["model"]["status"] == 200
        and bool(operator["model"]["body"].get("features")),
        "drift_present": operator["drift"]["status"] == 200
        and len(operator["drift"]["body"]) > 0,
        "queue_depth_present": isinstance(overview.get("queue_depth"), int),
    }
    result["checks"] = check
    result["summary"] = {
        "zones": status_body.get("zones"),
        "zone_count_api": zone_count,
        "zone_options": option_count,
        "model_version": status_body.get("model_version"),
        "last_ingest": status_body.get("last_ingest"),
        "last_source": status_body.get("last_source"),
        "freshness_minutes": status_body.get("freshness_minutes"),
        "stale": status_body.get("stale"),
        "active_alerts": status_body.get("active_alerts"),
        "sources": overview.get("sources"),
        "queue_depth": overview.get("queue_depth"),
        "services": [
            {
                "key": service.get("key"),
                "status": service.get("status"),
                "detail": service.get("detail"),
            }
            for service in services
        ],
        "drift": operator["drift"]["body"],
        "alerts_summary": operator["alerts"]["body"],
        "notifications_summary": operator["notifications"]["body"],
    }
    for key in ("zone_options", "cells"):
        item = public[key]
        body = item.pop("body", None)
        if isinstance(body, list):
            item["body_summary"] = {"type": "list", "count": len(body)}
        elif isinstance(body, dict):
            features = body.get("features")
            item["body_summary"] = {
                "type": "FeatureCollection",
                "features": len(features) if isinstance(features, list) else None,
                "meta": body.get("meta"),
            }
        else:
            item["body_summary"] = {"type": type(body).__name__}
    result["ok"] = all(check.values())
    (OUT / "integracion.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    lines = [
        f"Verificación de integración SIGRIF · {result['generated_at']}",
        f"URL: {BASE_URL}",
        "",
        "Checks:",
    ]
    for key, value in check.items():
        lines.append(f"  {'OK' if value else 'FALLA'}  {key}")
    lines.extend(
        [
            "",
            f"Zonas status: {status_body.get('zones')}",
            f"Zonas GET /zones/options: {zone_count}",
            f"Modelo: {status_body.get('model_version')}",
            f"Última ingesta: {status_body.get('last_ingest')} ({status_body.get('last_source')})",
            f"Frescura: {status_body.get('freshness_minutes')} min",
            f"Cola SQS: {overview.get('queue_depth')} mensajes",
            "",
            "Servicios:",
        ]
    )
    for service in services:
        lines.append(
            f"  {service.get('key')}: {service.get('status')} · {service.get('detail')}"
        )
    lines.extend(["", "Drift PSI:"])
    for item in operator["drift"]["body"]:
        lines.append(
            f"  {item.get('feature')}: PSI={item.get('psi')} estado={item.get('status')} "
            f"muestras={item.get('samples')}"
        )
    (OUT / "integracion.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def main() -> int:
    result = run()
    print(json.dumps({"ok": result["ok"], "checks": result["checks"]}, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
