"""Business operations for the item manager."""

from sqlalchemy.orm import Session

from app.models.item import Item
from app.repositories import item_repository
from app.schemas.item import ItemCreate


class ItemNotFoundError(Exception):
    """Raised when a requested item does not exist."""


def create_item(db: Session, payload: ItemCreate) -> Item:
    """Apply item creation rules and persist the new item."""
    return item_repository.create(
        db,
        title=payload.title.strip(),
        description=payload.description,
    )


def list_items(db: Session) -> list[Item]:
    """Return all stored items."""
    return item_repository.list_all(db)


def delete_item(db: Session, item_id: int) -> None:
    """Delete an item or raise when the identifier is unknown."""
    item = item_repository.get(db, item_id)
    if item is None:
        raise ItemNotFoundError(item_id)
    item_repository.delete(db, item)
