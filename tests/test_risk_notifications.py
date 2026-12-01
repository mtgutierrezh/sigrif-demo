from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from sigrif.api import main
from sigrif.auth import get_current_user
from sigrif.config import settings
from sigrif.db import get_session

NOW = datetime.now(UTC)

ZONE = SimpleNamespace(id=1, name="Cerro Ñielol", comuna="Valparaíso")

CHANGE = SimpleNamespace(
    id=10,
    zone_id=1,
    alert_id=5,
    evaluation_id=7,
    event_type="cambio_nivel",
    level_from="Medio",
    level_to="Alto",
    title="El nivel de riesgo sube de Medio a Alto",
    detail="Cerro Ñielol (Valparaíso). Evaluación #7 con P(Alto)=0.82.",
    actor="operadora",
    created_at=NOW,
    read_at=None,
    read_by=None,
)

ALERT = SimpleNamespace(
    **{
        **CHANGE.__dict__,
        "id": 11,
        "event_type": "alerta_alto",
        "level_from": None,
        "level_to": "Alto",
        "title": "Alerta de nivel Alto",
    }
)


class Rows:
    def __init__(self, items):
        self.items = list(items)

    def all(self):
        return self.items


class FakeSession:
    def __init__(self, items):
        self.items = items
        self.statement = None

    def execute(self, statement):
        self.statement = statement
        return Rows(self.items)


@pytest.fixture(autouse=True)
def clear_overrides():
    yield
    main.app.dependency_overrides.clear()


def _client(session: FakeSession) -> TestClient:
    main.app.dependency_overrides[get_session] = lambda: session
    return TestClient(main.app)


@pytest.mark.parametrize("groups", [["usuarios"], ["operadores"]])
def test_risk_notifications_available_to_authenticated_users(groups: list[str]) -> None:
    session = FakeSession([(CHANGE, ZONE)])
    main.app.dependency_overrides[get_current_user] = lambda: {
        "sub": "user-1",
        "cognito:groups": groups,
    }

    response = _client(session).get("/api/v1/notifications/risk")

    assert response.status_code == 200
    body = response.json()
    assert body[0]["zone_name"] == "Cerro Ñielol"
    assert body[0]["detail"] == "Cerro Ñielol (Valparaíso) pasó de Medio a Alto."
    assert set(body[0]) == {
        "id",
        "zone_id",
        "zone_name",
        "comuna",
        "event_type",
        "level_from",
        "level_to",
        "title",
        "detail",
        "created_at",
    }
    assert "actor" not in body[0]
    assert "read_at" not in body[0]
    assert "alert_id" not in body[0]
    assert "evaluation_id" not in body[0]


def test_risk_notifications_require_token() -> None:
    session = FakeSession([])
    main.app.dependency_overrides[get_session] = lambda: session
    previous = settings.auth_enabled
    settings.auth_enabled = True
    try:
        response = TestClient(main.app).get("/api/v1/notifications/risk")
    finally:
        settings.auth_enabled = previous

    assert response.status_code == 401


def test_risk_notifications_sanitize_alert_detail() -> None:
    session = FakeSession([(ALERT, ZONE)])
    main.app.dependency_overrides[get_current_user] = lambda: {
        "sub": "user-1",
        "cognito:groups": ["usuarios"],
    }

    response = _client(session).get("/api/v1/notifications/risk?limit=10")

    assert response.status_code == 200
    detail = response.json()[0]["detail"]
    assert detail == "Cerro Ñielol (Valparaíso) tiene una alerta de nivel Alto."
    statement = str(session.statement)
    assert "notifications.event_type IN" in statement
    assert "notifications.created_at >=" in statement
