"""Persistence operations for items."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.item import Item


def create(db: Session, *, title: str, description: str | None) -> Item:
    """Persist an item and return its refreshed database representation."""
    item = Item(title=title, description=description)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def list_all(db: Session) -> list[Item]:
    """Return all items in insertion order."""
    return list(db.scalars(select(Item).order_by(Item.id)).all())


def get(db: Session, item_id: int) -> Item | None:
    """Return one item by its primary key."""
    return db.get(Item, item_id)


def delete(db: Session, item: Item) -> None:
    """Delete and commit an existing item."""
    db.delete(item)
    db.commit()
