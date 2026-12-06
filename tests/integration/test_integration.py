"""Endpoint tests that run against the PostgreSQL service in Compose."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.core.database import SessionLocal, engine
from app.main import app
from app.models.item import Item


@pytest.fixture(scope="module")
def client():
    if engine.dialect.name != "postgresql":
        pytest.skip("Integration tests require the PostgreSQL DATABASE_URL from Compose")
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clear_items():
    if engine.dialect.name == "postgresql":
        with SessionLocal() as db:
            db.execute(delete(Item))
            db.commit()


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_list_and_delete_item(client: TestClient) -> None:
    created = client.post("/items", json={"title": "Integration item", "description": "from postgres"})
    assert created.status_code == 201
    item = created.json()
    assert item["title"] == "Integration item"
    assert item["id"] > 0

    listed = client.get("/items")
    assert listed.status_code == 200
    assert any(row["id"] == item["id"] for row in listed.json())

    deleted = client.delete(f"/items/{item['id']}")
    assert deleted.status_code == 204
    assert all(row["id"] != item["id"] for row in client.get("/items").json())


def test_delete_missing_item_returns_404(client: TestClient) -> None:
    response = client.delete("/items/2147483647")
    assert response.status_code == 404
