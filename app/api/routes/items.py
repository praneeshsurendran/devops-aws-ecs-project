"""Item management routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemRead
from app.services import item_service

router = APIRouter(prefix="/items", tags=["items"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, db: DbSession) -> Item:
    """Validate and persist a new item."""
    return item_service.create_item(db, payload)


@router.get("", response_model=list[ItemRead])
def list_items(db: DbSession) -> list[Item]:
    """Return all items in insertion order."""
    return item_service.list_items(db)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: DbSession) -> Response:
    """Delete an item, returning 404 when it does not exist."""
    try:
        item_service.delete_item(db, item_id)
    except item_service.ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found") from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
