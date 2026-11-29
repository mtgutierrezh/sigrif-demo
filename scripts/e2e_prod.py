"""Prueba funcional E2E contra el despliegue de producción de SIGRIF.

Abre Chromium headless, recorre el login real de Cognito, valida el mapa y el
panel de una zona, descarga los reportes PDF/CSV con el token de la sesión y
visita las vistas de alertas, historial y notificaciones. Guarda capturas,
reportes y un resumen JSON en docs/evidencias/pruebas/e2e.

Uso:
    SIGRIF_E2E_USER=... SIGRIF_E2E_PASSWORD=... python3 scripts/e2e_prod.py

Requiere el paquete del sistema websocket-client y Chromium. No escribe
credenciales ni tokens en los archivos de evidencia.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import socket
import subprocess
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import websocket

BASE_URL = os.getenv("SIGRIF_BASE_URL", "https://sigrif-valparaiso.duckdns.org")
ZONE_ID = int(os.getenv("SIGRIF_E2E_ZONE", "220"))
EVIDENCE_DIR = Path(os.getenv("SIGRIF_E2E_OUT", "docs/evidencias/pruebas/e2e")).resolve()
CHROMIUM = os.getenv("SIGRIF_CHROMIUM", "chromium")
USER = os.getenv("SIGRIF_E2E_USER", "")
PASSWORD = os.getenv("SIGRIF_E2E_PASSWORD", "")


class CDPError(RuntimeError):
    pass


class CDP:
    def __init__(self, websocket_url: str, timeout: float = 30.0) -> None:
        self.ws = websocket.create_connection(websocket_url, timeout=timeout)
        self._counter = 0
        self.events: list[dict[str, Any]] = []

    def call(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._counter += 1
        request_id = self._counter
        self.ws.send(json.dumps({"id": request_id, "method": method, "params": params or {}}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("id") == request_id:
                if "error" in message:
                    raise CDPError(f"{method}: {message['error']}")
                return message.get("result", {})
            self.events.append(message)

    def evaluate(self, expression: str) -> Any:
        result = self.call(
            "Runtime.evaluate",
            {
                "expression": expression,
                "awaitPromise": True,
                "returnByValue": True,
                "userGesture": True,
            },
        )
        if result.get("exceptionDetails"):
            details = result["exceptionDetails"]
            raise CDPError(f"JavaScript falló: {details.get('text')}")
        return result.get("result", {}).get("value")

    def wait_for(
        self,
        expression: str,
        timeout: float = 30.0,
        interval: float = 0.4,
        description: str = "",
    ) -> Any:
        deadline = time.monotonic() + timeout
        last_error: Exception | None = None
        while time.monotonic() < deadline:
            try:
                value = self.evaluate(expression)
                if value:
                    return value
            except Exception as exc:
                last_error = exc
            time.sleep(interval)
        suffix = f" ({description})" if description else ""
        raise CDPError(f"Timeout esperando {expression!r}{suffix}: {last_error}")

    def navigate(self, url: str, settle: float = 3.0) -> None:
        self.call("Page.navigate", {"url": url})
        self.wait_for("document.readyState === 'complete'", timeout=30, description=url)
        time.sleep(settle)

    def screenshot(self, path: Path, full_page: bool = False) -> None:
        if full_page:
            metrics = self.call("Page.getLayoutMetrics")
            content = metrics.get("cssContentSize") or metrics.get("contentSize") or {}
            width = int(content.get("width", 1440))
            height = int(min(content.get("height", 1000), 6000))
            self.call(
                "Emulation.setDeviceMetricsOverride",
                {
                    "width": width,
                    "height": height,
                    "deviceScaleFactor": 1,
                    "mobile": False,
                },
            )
            time.sleep(0.5)
            result = self.call("Page.captureScreenshot", {"format": "png"})
            self.call("Emulation.clearDeviceMetricsOverride")
        else:
            result = self.call("Page.captureScreenshot", {"format": "png"})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(result["data"]))

    def close(self) -> None:
        try:
            self.ws.close()
        except Exception:
            pass


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _start_chromium(profile_dir: Path) -> tuple[subprocess.Popen[bytes], int]:
    if shutil.which(CHROMIUM) is None:
        raise SystemExit(f"No se encontró Chromium: {CHROMIUM}")
    if profile_dir.exists():
        shutil.rmtree(profile_dir)
    profile_dir.mkdir(parents=True, exist_ok=True)
    port = _free_port()
    process = subprocess.Popen(
        [
            CHROMIUM,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--disable-background-networking",
            "--window-size=1440,1000",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(
                f"http://127.0.0.1:{port}/json/version", timeout=1
            ) as response:
                json.load(response)
            return process, port
        except Exception:
            time.sleep(0.2)
    process.terminate()
    raise SystemExit("Chromium no expuso el puerto de depuración")


def _open_page(port: int) -> tuple[CDP, str]:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=5) as response:
        pages = json.load(response)
    page = next(item for item in pages if item["type"] == "page")
    cdp = CDP(page["webSocketDebuggerUrl"])
    cdp.call("Page.enable")
    cdp.call("Runtime.enable")
    cdp.call("Network.enable")
    cdp.call("Log.enable")
    version = cdp.call("Browser.getVersion")
    return cdp, str(version.get("product", "Chromium"))


def _click_button(cdp: CDP, text: str) -> bool:
    return bool(
        cdp.evaluate(
            """
            (() => {
              const wanted = %s.toLowerCase();
              const button = Array.from(document.querySelectorAll('button'))
                .find(item => item.offsetParent !== null &&
                  item.innerText.trim().toLowerCase() === wanted);
              if (!button) return false;
              button.scrollIntoView({block: 'center'});
              button.click();
              return true;
            })()
            """
            % json.dumps(text)
        )
    )


def _login(cdp: CDP, evidence_dir: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"ok": False}
    cdp.navigate(f"{BASE_URL}/mapa?zona={ZONE_ID}", settle=4)
    cdp.wait_for(
        "document.body.innerText.toUpperCase().includes('INGRESAR')",
        timeout=30,
        description="botón Ingresar",
    )
    if not _click_button(cdp, "INGRESAR"):
        raise CDPError("No se pudo pulsar Ingresar")
    cdp.wait_for(
        "Boolean(document.querySelector('input[name=username]'))",
        timeout=40,
        description="formulario Cognito",
    )
    cdp.screenshot(evidence_dir / "01_login_cognito.png")
    result["hosted_ui_url"] = cdp.evaluate("location.origin + location.pathname")
    filled = cdp.evaluate(
        """
        ((user, password) => {
          const form = Array.from(document.forms)
            .find(item => item.querySelector('input[name=username]'));
          if (!form) return false;
          const username = form.querySelector('input[name=username]');
          const secret = form.querySelector('input[name=password]');
          username.focus();
          username.value = user;
          username.dispatchEvent(new Event('input', {bubbles: true}));
          username.dispatchEvent(new Event('change', {bubbles: true}));
          secret.focus();
          secret.value = password;
          secret.dispatchEvent(new Event('input', {bubbles: true}));
          secret.dispatchEvent(new Event('change', {bubbles: true}));
          const submit = form.querySelector('input[name=signInSubmitButton]');
          submit.click();
          return true;
        })(%s, %s)
        """
        % (json.dumps(USER), json.dumps(PASSWORD))
    )
    if not filled:
        raise CDPError("No se pudo completar el formulario de Cognito")
    cdp.wait_for(
        "location.hostname === %s" % json.dumps("sigrif-valparaiso.duckdns.org"),
        timeout=60,
        description="retorno desde Cognito",
    )
    cdp.wait_for(
        "location.pathname === '/mapa' || location.pathname === '/'",
        timeout=60,
        description="mapa después del login",
    )
    cdp.wait_for(
        "document.body.innerText.toUpperCase().includes('SALIR')",
        timeout=45,
        description="sesión autenticada",
    )
    token_present = cdp.evaluate(
        "Object.keys(sessionStorage).some(key => key.startsWith('oidc.user:') && "
        "JSON.parse(sessionStorage.getItem(key)).access_token)"
    )
    result["ok"] = bool(token_present)
    result["authenticated"] = bool(token_present)
    result["final_url"] = cdp.evaluate("location.href")
    return result


def _zone_panel(cdp: CDP, evidence_dir: Path) -> dict[str, Any]:
    cdp.navigate(f"{BASE_URL}/mapa?zona={ZONE_ID}", settle=5)
    cdp.wait_for(
        "Boolean(document.querySelector('aside[aria-label=\"Detalle de la zona\"]'))",
        timeout=45,
        description="panel de zona",
    )
    cdp.wait_for(
        "document.body.innerText.includes('probabilidad de Alto')",
        timeout=30,
        description="probabilidad de Alto",
    )
    time.sleep(1)
    cdp.screenshot(evidence_dir / "02_mapa_zona.png")
    panel = cdp.evaluate(
        """
        (() => {
          const aside = document.querySelector('aside[aria-label="Detalle de la zona"]');
          return aside ? aside.innerText : document.body.innerText;
        })()
        """
    )
    panel_text = str(panel)
    badge = cdp.evaluate(
        "document.querySelector('aside[aria-label=\"Detalle de la zona\"] .badge')?.innerText || ''"
    )
    risk_level = {
        "BAJO": "Bajo",
        "MEDIO": "Medio",
        "ALTO": "Alto",
    }.get(str(badge).strip().upper())
    probability = None
    lines = [line.strip() for line in panel_text.splitlines() if line.strip()]
    for index, line in enumerate(lines):
        if "probabilidad de Alto" in line:
            for candidate in lines[index + 1 : index + 4]:
                try:
                    probability = float(candidate.replace(",", "."))
                    break
                except ValueError:
                    continue
        if probability is not None:
            break
    leaflet = cdp.evaluate("Boolean(document.querySelector('.leaflet-container'))")
    zone_name = None
    heading = cdp.evaluate(
        "document.querySelector('aside[aria-label=\"Detalle de la zona\"] h2')?.innerText || ''"
    )
    zone_name = str(heading).strip() or None
    return {
        "url": cdp.evaluate("location.href"),
        "leaflet_container": bool(leaflet),
        "zone_name": zone_name,
        "risk_level": risk_level,
        "probability_alto": probability,
        "panel_excerpt": "\n".join(lines[:28]),
    }


def _download_report(cdp: CDP, kind: str, evidence_dir: Path) -> dict[str, Any]:
    url = f"/api/v1/zones/{ZONE_ID}/report.{kind}"
    payload = cdp.evaluate(
        """
        (async (url) => {
          const entry = Object.entries(sessionStorage)
            .find(([key]) => key.startsWith('oidc.user:'));
          if (!entry) return {error: 'sin sesión OIDC'};
          const token = JSON.parse(entry[1]).access_token;
          const response = await fetch(url, {headers: {Authorization: `Bearer ${token}`}});
          const buffer = await response.arrayBuffer();
          const bytes = new Uint8Array(buffer);
          let binary = '';
          const chunk = 0x8000;
          for (let offset = 0; offset < bytes.length; offset += chunk) {
            binary += String.fromCharCode.apply(null, bytes.subarray(offset, offset + chunk));
          }
          return {
            status: response.status,
            content_type: response.headers.get('content-type'),
            content_disposition: response.headers.get('content-disposition'),
            bytes: bytes.length,
            body: btoa(binary),
          };
        })(%s)
        """
        % json.dumps(url)
    )
    if payload.get("error"):
        raise CDPError(str(payload["error"]))
    data = base64.b64decode(payload.get("body", ""))
    target = evidence_dir / f"reporte_zona_{ZONE_ID}.{kind}"
    target.write_bytes(data)
    payload.pop("body", None)
    try:
        payload["saved_to"] = str(target.relative_to(Path.cwd()))
    except ValueError:
        payload["saved_to"] = str(target)
    payload["ok"] = payload.get("status") == 200 and len(data) > 0
    return payload


def _click_report_button(cdp: CDP, kind: str) -> dict[str, Any]:
    clicked = _click_button(cdp, kind.upper())
    if not clicked:
        return {"clicked": False}
    try:
        cdp.wait_for(
            "Array.from(document.querySelectorAll('button')).some(b => "
            "b.innerText.trim().toUpperCase() === %s && !b.disabled)" % json.dumps(kind.upper()),
            timeout=30,
            description=f"descarga {kind}",
        )
        return {"clicked": True, "completed": True}
    except CDPError as exc:
        return {"clicked": True, "completed": False, "error": str(exc)}


def _page_check(cdp: CDP, path: str, expected: str, screenshot: Path) -> dict[str, Any]:
    cdp.navigate(f"{BASE_URL}{path}", settle=5)
    try:
        cdp.wait_for(
            "document.body.innerText.includes(%s)" % json.dumps(expected),
            timeout=45,
            description=path,
        )
        loaded = True
    except CDPError:
        loaded = False
    time.sleep(1)
    cdp.screenshot(screenshot, full_page=True)
    body = str(cdp.evaluate("document.body.innerText")).strip()
    return {
        "path": path,
        "url": cdp.evaluate("location.href"),
        "expected_text": expected,
        "loaded": loaded,
        "title": cdp.evaluate("document.title"),
        "text_excerpt": "\n".join(body.splitlines()[:24]),
    }


def _console_errors(cdp: CDP) -> list[str]:
    errors: list[str] = []
    for event in cdp.events:
        method = event.get("method")
        params = event.get("params", {})
        if method == "Runtime.consoleAPICalled" and params.get("type") == "error":
            parts = [
                str(item.get("value", item.get("description", "")))
                for item in params.get("args", [])
            ]
            errors.append(" ".join(parts)[:300])
        elif method == "Log.entryAdded":
            entry = params.get("entry", {})
            if entry.get("level") == "error":
                errors.append(f"{entry.get('source')}: {str(entry.get('text'))[:300]}")
        elif method == "Network.responseReceived":
            response = params.get("response", {})
            status = int(response.get("status", 0) or 0)
            if status >= 400:
                errors.append(f"http {status}: {response.get('url', '')}")
        elif method == "Network.loadingFailed" and not params.get("canceled"):
            errors.append(f"network: {params.get('errorText')} ({params.get('type')})")
    seen: set[str] = set()
    unique: list[str] = []
    for item in errors:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique[:30]


def run(evidence_dir: Path) -> dict[str, Any]:
    if not USER or not PASSWORD:
        raise SystemExit("Define SIGRIF_E2E_USER y SIGRIF_E2E_PASSWORD")
    evidence_dir.mkdir(parents=True, exist_ok=True)
    profile = Path("/tmp/opencode/sigrif-e2e-profile")
    process, port = _start_chromium(profile)
    cdp: CDP | None = None
    summary: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "base_url": BASE_URL,
        "zone_id": ZONE_ID,
        "steps": {},
        "screenshots": [],
        "console_errors": [],
        "ok": False,
    }
    try:
        cdp, browser = _open_page(port)
        summary["browser"] = browser
        summary["steps"]["login"] = _login(cdp, evidence_dir)
        summary["screenshots"].append("01_login_cognito.png")
        summary["steps"]["mapa_zona"] = _zone_panel(cdp, evidence_dir)
        summary["screenshots"].append("02_mapa_zona.png")
        summary["steps"]["pdf_click"] = _click_report_button(cdp, "pdf")
        summary["steps"]["pdf"] = _download_report(cdp, "pdf", evidence_dir)
        summary["steps"]["csv_click"] = _click_report_button(cdp, "csv")
        summary["steps"]["csv"] = _download_report(cdp, "csv", evidence_dir)
        pages = (
            ("alertas", "/alertas", "Alertas", "03_alertas.png"),
            ("historial", "/historial", "Historial de evaluaciones", "04_historial.png"),
            (
                "notificaciones",
                "/notificaciones",
                "Centro de notificaciones",
                "05_notificaciones.png",
            ),
        )
        for key, path, expected, filename in pages:
            summary["steps"][key] = _page_check(
                cdp,
                path,
                expected,
                evidence_dir / filename,
            )
            summary["screenshots"].append(filename)
        summary["console_errors"] = _console_errors(cdp)
        login_ok = summary["steps"]["login"].get("ok", False)
        zone_ok = bool(summary["steps"]["mapa_zona"].get("risk_level")) and bool(
            summary["steps"]["mapa_zona"].get("probability_alto") is not None
        )
        reports_ok = all(summary["steps"][key].get("ok") for key in ("pdf", "csv"))
        pages_ok = all(
            summary["steps"][key].get("loaded")
            for key in ("alertas", "historial", "notificaciones")
        )
        summary["checks"] = {
            "login": login_ok,
            "mapa_y_panel": zone_ok,
            "reportes_pdf_csv": reports_ok,
            "vistas_operador": pages_ok,
        }
        summary["ok"] = login_ok and zone_ok and reports_ok and pages_ok
        return summary
    finally:
        if cdp is not None:
            cdp.close()
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
        shutil.rmtree(profile, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="E2E de producción SIGRIF")
    parser.add_argument("--out", default=str(EVIDENCE_DIR), help="directorio de evidencias")
    args = parser.parse_args()
    evidence_dir = Path(args.out).resolve()
    summary = run(evidence_dir)
    summary_path = evidence_dir / "resumen_e2e.json"
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary["checks"], ensure_ascii=False))
    print(f"evidencia: {summary_path}")
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
