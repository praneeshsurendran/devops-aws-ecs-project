"""Environment-backed application settings."""

import os


def _database_url() -> str:
    url = os.getenv("DATABASE_URL", "sqlite:///./items.db")
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url.removeprefix("postgres://")
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url.removeprefix("postgresql://")
    return url


DATABASE_URL = _database_url()
APP_NAME = os.getenv("APP_NAME", "Task and Item Manager")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
