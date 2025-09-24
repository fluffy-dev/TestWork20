from src.core.database.settings import settings as database_settings

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional

class DBSessionManager:
    def __init__(self, url: str):
        self.url = url
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None

    async def create_connection(self) -> AsyncIOMotorDatabase:
        self.client: AsyncIOMotorClient = AsyncIOMotorClient(self.url)
        self.db: AsyncIOMotorDatabase = self.client.get_default_database()
        return self.db

    async def close_connection(self):
        self.client.close()

db_manager = DBSessionManager(database_settings.url)