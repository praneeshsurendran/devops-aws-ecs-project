"""Fast unit tests for schemas and item construction."""

import pytest
from pydantic import ValidationError

from app.models.item import Item
from app.schemas.item import ItemCreate
from app.services.item_service import create_item


def test_item_create_accepts_valid_values() -> None:
    payload = ItemCreate(title="Write docs", description="API documentation")
    assert payload.title == "Write docs"
    assert payload.description == "API documentation"


@pytest.mark.parametrize("title", ["", "   ", "x" * 201])
def test_item_create_rejects_invalid_title(title: str) -> None:
    with pytest.raises(ValidationError):
        ItemCreate(title=title)


def test_create_item_applies_business_rules_and_persists(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.repositories import item_repository

    fake_session = object()

    def fake_create(db, *, title, description):
        assert db is fake_session
        return Item(title=title, description=description)

    monkeypatch.setattr(item_repository, "create", fake_create)
    item = create_item(fake_session, ItemCreate(title="  Buy milk  "))

    assert item.title == "Buy milk"
    assert item.description is None
