"""Application factory and ASGI entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import health, items
from app.core.config import APP_NAME, APP_VERSION
from app.core.database import Base, engine
from app.models import Item  # noqa: F401 - registers the model with Base.metadata


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create missing tables when the service starts."""
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    application = FastAPI(title=APP_NAME, version=APP_VERSION, lifespan=lifespan)
    application.include_router(health.router)
    application.include_router(items.router)
    return application


app = create_app()
