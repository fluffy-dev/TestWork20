from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.core.config import database_settings
from src.core.exceptions import DBConnectionNotEstablishedError


class DBSessionManager:
    """
    Manages the lifecycle of the MongoDB database connection.

    This class acts as a singleton manager for the Motor client and database
    instance, ensuring that the connection is established once and reused
    throughout the application's lifespan.

    Attributes:
        url: The MongoDB connection URL.
        _client: The active AsyncIOMotorClient instance.
        _db: The active AsyncIOMotorDatabase instance.
    """

    def __init__(self, url: str):
        """
        Initializes the DBSessionManager.

        Args:
            url: The MongoDB connection string.
        """
        self.url = url
        self._client: Optional[AsyncIOMotorClient] = None
        self._db: Optional[AsyncIOMotorDatabase] = None

    async def create_connection(self):
        """Establishes the connection to the MongoDB server."""
        self._client = AsyncIOMotorClient(self.url)
        self._db = self._client.get_default_database()

    async def close_connection(self):
        """Closes the connection to the MongoDB server."""
        if self._client:
            self._client.close()

    @property
    def db(self) -> AsyncIOMotorDatabase:
        """
        Retrieves the active database instance.

        Raises:
            DBConnectionNotEstablishedError: If the database connection has not
                                             been initialized.

        Returns:
            The active AsyncIOMotorDatabase instance.
        """
        if self._db is None:
            raise DBConnectionNotEstablishedError()
        return self._db


db_manager = DBSessionManager(database_settings.url)


async def get_db() -> AsyncIOMotorDatabase:
    """
    Dependency to get the database session.

    Returns:
        The active AsyncIOMotorDatabase instance.
    """
    return db_manager.db