from contextlib import asynccontextmanager
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.core.config import settings

class DBMotorClient:
    """A wrapper for the Motor client to manage the connection."""
    client: AsyncIOMotorClient | None = None
    db: AsyncIOMotorDatabase | None = None

db_client = DBMotorClient()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages the database connection pool lifespan.

    On application startup, it initializes the Motor client and gets the
    database. On shutdown, it properly closes the connection.
    """
    db_client.client = AsyncIOMotorClient(settings.MONGO_URL)
    # Assumes the database name is part of the MONGO_URL
    db_client.db = db_client.client.get_default_database()
    print("Database connection established.")
    yield
    db_client.client.close()
    print("Database connection closed.")


def get_db() -> AsyncIOMotorDatabase:
    """

    Dependency to get the current database instance.

    Returns:
        AsyncIOMotorDatabase: The active Motor database instance.
    """
    if db_client.db is None:
        # This should not happen if the lifespan event is working correctly
        raise RuntimeError("Database connection has not been initialized.")
    return db_client.db