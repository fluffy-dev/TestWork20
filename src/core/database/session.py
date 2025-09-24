from fastapi import Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.core.database.database import db_manager

ISession = Annotated[AsyncIOMotorDatabase, Depends(db_manager.create_connection)]