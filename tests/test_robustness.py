"""Pruebas de robustez y validación adversarial de la API.

Cubren rangos fuera de límite, tipos incorrectos, campos faltantes, límites
permitidos, JWT manipulado o vencido, separación de grupos Cognito y cargas OCR
inválidas. Todas las peticiones usan la aplicación FastAPI real; la sesión de
base de datos se reemplaza por un doble de prueba para no tocar PostgreSQL.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any

import jwt as pyjwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from sigrif import auth
from sigrif.api import main
from sigrif.config import settings
from sigrif.db import get_session
from sigrif.models import Zone

ZONE = SimpleNamespace(
    id=1,
    name="Valparaiso",
    comuna="Valparaiso",
    risk_level="Alto",
    risk_score=0.8,
    last_source="manual",
    last_alert_at=None,
    updated_at=datetime.now(UTC),
)

VALID_FEATURES: dict[str, Any] = {
    "temperature": 32.0,
    "humidity": 25.0,
    "wind_speed": 55.0,
    "vegetation": 0.8,
    "historical_fires": 9,
    "slope": 28.0,
}

PREDICTION = {
    "risk_level": "Medio",
    "risk_score": 0.51,
    "probabilities": {"Bajo": 0.09, "Medio": 0.51, "Alto": 0.4},
    "model_version": "random-forest-0.2.0",
    "factors": [],
    "scenario": None,
}


class FakeSession:
    def __init__(self) -> None:
        self.added: list[Any] = []

    def get(self, model: Any, key: int) -> Any:
        return ZONE if model is Zone and key == 1 else None

    def add(self, item: Any) -> None:
        self.added.append(item)

    def flush(self) -> None:
        for index, item in enumerate(self.added, start=1):
            if getattr(item, "id", None) is None:
                item.id = index
            if getattr(item, "created_at", None) is None:
                item.created_at = datetime.now(UTC)

    def commit(self) -> None:
        return None

    def refresh(self, _item: Any) -> None:
        return None

    def scalar(self, _statement: Any) -> None:
        return None


class FakeSigningKey:
    def __init__(self, key: Any) -> None:
        self.key = key


class FakeJwks:
    def __init__(self, public_key: Any) -> None:
        self.public_key = public_key

    def get_signing_key_from_jwt(self, _token: str) -> FakeSigningKey:
        return FakeSigningKey(self.public_key)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(main, "predict_risk", lambda features, **_: dict(PREDICTION))
    main.app.dependency_overrides[get_session] = lambda: FakeSession()
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()


@pytest.fixture
def cognito_keys(monkeypatch: pytest.MonkeyPatch) -> tuple[Any, Any]:
    monkeypatch.setattr(settings, "auth_enabled", True)
    monkeypatch.setattr(settings, "cognito_user_pool_id", "us-east-2_pruebas")
    monkeypatch.setattr(settings, "cognito_client_id", "cliente-pruebas")
    monkeypatch.setattr(settings, "cognito_region", "us-east-2")
    server_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    attacker_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(
        auth,
        "_jwks_client",
        lambda: FakeJwks(server_key.public_key()),
    )
    return server_key, attacker_key


def _claims(expiration: datetime | None = None) -> dict[str, Any]:
    return {
        "sub": "operador-prueba",
        "token_use": "access",
        "client_id": "cliente-pruebas",
        "iss": "https://cognito-idp.us-east-2.amazonaws.com/us-east-2_pruebas",
        "cognito:groups": ["operadores"],
        "exp": expiration or datetime.now(UTC) + timedelta(hours=1),
    }


@pytest.mark.parametrize(
    "payload",
    [
        {**VALID_FEATURES, "temperature": 50.1},
        {**VALID_FEATURES, "temperature": -10.1},
        {**VALID_FEATURES, "humidity": -1},
        {**VALID_FEATURES, "humidity": 100.1},
        {**VALID_FEATURES, "wind_speed": -0.1},
        {**VALID_FEATURES, "wind_speed": 150.1},
        {**VALID_FEATURES, "vegetation": -0.1},
        {**VALID_FEATURES, "vegetation": 1.1},
        {**VALID_FEATURES, "historical_fires": -1},
        {**VALID_FEATURES, "historical_fires": 501},
        {**VALID_FEATURES, "slope": -0.1},
        {**VALID_FEATURES, "slope": 60.1},
        {**VALID_FEATURES, "temperature": "caliente"},
        {**VALID_FEATURES, "humidity": None},
        {**VALID_FEATURES, "vegetation": [0.5]},
    ],
)
def test_out_of_range_or_wrong_type_payloads_are_rejected(
    client: TestClient,
    payload: dict[str, Any],
) -> None:
    response = client.post("/api/v1/zones/1/evaluate", json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize(
    "missing", ["temperature", "humidity", "wind_speed", "vegetation", "slope"]
)
def test_missing_payload_fields_are_rejected(client: TestClient, missing: str) -> None:
    payload = dict(VALID_FEATURES)
    del payload[missing]
    response = client.post("/api/v1/zones/1/evaluate", json=payload)
    assert response.status_code == 422


def test_non_object_payload_is_rejected(client: TestClient) -> None:
    response = client.post("/api/v1/zones/1/evaluate", json=[1, 2, 3])
    assert response.status_code == 422


def test_boundary_values_are_accepted(client: TestClient) -> None:
    payload = {
        "temperature": -10,
        "humidity": 0,
        "wind_speed": 0,
        "vegetation": 0,
        "historical_fires": 0,
        "slope": 0,
    }
    response = client.post("/api/v1/zones/1/evaluate", json=payload)
    assert response.status_code == 200

    upper = {
        "temperature": 50,
        "humidity": 100,
        "wind_speed": 150,
        "vegetation": 1,
        "historical_fires": 500,
        "slope": 60,
    }
    response = client.post("/api/v1/zones/1/evaluate", json=upper)
    assert response.status_code == 200


def test_tampered_jwt_signature_is_rejected(
    client: TestClient,
    cognito_keys: tuple[Any, Any],
) -> None:
    _, attacker_key = cognito_keys
    token = pyjwt.encode(_claims(), attacker_key, algorithm="RS256", headers={"kid": "prueba"})
    response = client.get(
        "/api/v1/ops/overview",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_expired_jwt_is_rejected(
    client: TestClient,
    cognito_keys: tuple[Any, Any],
) -> None:
    server_key, _ = cognito_keys
    expired = datetime.now(UTC) - timedelta(minutes=5)
    token = pyjwt.encode(
        _claims(expired),
        server_key,
        algorithm="RS256",
        headers={"kid": "prueba"},
    )
    response = client.get(
        "/api/v1/ops/overview",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_malformed_jwt_is_rejected(client: TestClient, cognito_keys: tuple[Any, Any]) -> None:
    response = client.get(
        "/api/v1/ops/overview",
        headers={"Authorization": "Bearer esto.no.es.un.jwt"},
    )
    assert response.status_code == 401


def test_valid_jwt_without_operator_group_is_forbidden(
    client: TestClient,
    cognito_keys: tuple[Any, Any],
) -> None:
    server_key, _ = cognito_keys
    claims = _claims()
    claims["cognito:groups"] = ["usuarios"]
    token = pyjwt.encode(claims, server_key, algorithm="RS256", headers={"kid": "prueba"})
    response = client.get(
        "/api/v1/ops/overview",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_ocr_rejects_unsupported_content_type(client: TestClient) -> None:
    response = client.post(
        "/api/v1/field-reports/ocr",
        files={"file": ("ficha.txt", b"texto plano", "text/plain")},
    )
    assert response.status_code == 415


def test_ocr_rejects_content_type_mismatch(client: TestClient) -> None:
    response = client.post(
        "/api/v1/field-reports/ocr",
        files={"file": ("ficha.png", b"no es una imagen", "image/png")},
    )
    assert response.status_code == 415


def test_ocr_requires_a_file(client: TestClient) -> None:
    response = client.post("/api/v1/field-reports/ocr")
    assert response.status_code == 422


def test_ocr_rejects_oversized_image(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "ocr_max_bytes", 4)
    response = client.post(
        "/api/v1/field-reports/ocr",
        files={"file": ("ficha.png", b"\x89PNG\r\n\x1a\nextra", "image/png")},
    )
    assert response.status_code == 413
