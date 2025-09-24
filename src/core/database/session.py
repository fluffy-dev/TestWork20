from fastapi import Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.core.database.database import db_manager

ISession: type[AsyncIOMotorDatabase] = Annotated[AsyncIOMotorDatabase, Depends(db_manager.get_db)]