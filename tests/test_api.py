import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

os.environ["DATABASE_URL"] = "sqlite://"

import calculator_service.database as database
import calculator_service.main as main


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    monkeypatch.setattr(database, "engine", test_engine)
    monkeypatch.setattr(main, "engine", test_engine)
    with TestClient(main.app) as test_client:
        yield test_client
    test_engine.dispose()


@pytest.mark.parametrize(
    ("operation", "expected"),
    [("add", 15), ("subtract", 9), ("multiply", 36), ("divide", 4)],
)
def test_operations_and_history(client: TestClient, operation: str, expected: float):
    response = client.post("/calculate", json={"a": 12, "b": 3, "operation": operation})
    assert response.status_code == 201
    assert response.json()["result"] == expected
    assert len(client.get("/calculations").json()) == 1


def test_division_by_zero_is_rejected(client: TestClient):
    response = client.post("/calculate", json={"a": 12, "b": 0, "operation": "divide"})
    assert response.status_code == 400
    assert client.get("/calculations").json() == []


def test_invalid_operation_is_rejected(client: TestClient):
    response = client.post("/calculate", json={"a": 1, "b": 2, "operation": "square"})
    assert response.status_code == 422


def test_health_checks_database(client: TestClient):
    assert client.get("/health").json() == {"status": "ok"}
