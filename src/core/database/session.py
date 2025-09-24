from fastapi import Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.core.database.database import get_db

ISession: type[AsyncIOMotorDatabase] = Annotated[AsyncIOMotorDatabase, Depends(get_db)]