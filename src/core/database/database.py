from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.core.database.settings import settings as database_settings
from src.core.exceptions import DBConnectionNotEstablishedError


class DBSessionManager:
    """Manages the lifecycle of the MongoDB database connection.

    This class acts as a singleton manager for the Motor client and database
    instance, ensuring that the connection is established once and reused
    throughout the application's lifespan.

    Attributes:
        url: The MongoDB connection URL.
        client: The active AsyncIOMotorClient instance.
        db: The active AsyncIOMotorDatabase instance.
    """
    def __init__(self, url: str):
        """Initializes the DBSessionManager.

        Args:
            url: The MongoDB connection string.
        """
        self.url = url
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None

    async def create_connection(self):
        """Establishes the connection to the MongoDB server."""
        self.client = AsyncIOMotorClient(self.url)
        self.db = self.client.get_default_database()

    async def get_db(self) -> AsyncIOMotorDatabase:
        """Retrieves the active database instance.

        Raises:
            DBConnectionNotEstablishedError: If the database connection has not
                                             been initialized.

        Returns:
            The active AsyncIOMotorDatabase instance.
        """
        if self.db is None:
            raise DBConnectionNotEstablishedError()
        return self.db

    async def close_connection(self):
        """Closes the connection to the MongoDB server."""
        if self.client:
            self.client.close()

db_manager = DBSessionManager(database_settings.url)