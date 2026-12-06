"""Acceptance checks against an already deployed service."""

import os

import httpx
import pytest


BASE_URL = os.getenv("BASE_URL")
pytestmark = pytest.mark.skipif(not BASE_URL, reason="Set BASE_URL to run deployed acceptance tests")


def test_live_health() -> None:
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_live_item_lifecycle() -> None:
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        created = client.post("/items", json={"title": "Acceptance item", "description": "temporary"})
        assert created.status_code == 201
        item_id = created.json()["id"]
        try:
            listed = client.get("/items")
            assert listed.status_code == 200
            assert any(item["id"] == item_id for item in listed.json())
        finally:
            deleted = client.delete(f"/items/{item_id}")
        assert deleted.status_code == 204
