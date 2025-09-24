from src.core.database.database import db_manager

from contextlib import asynccontextmanager
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages the database connection pool lifespan.

    On application startup, it initializes the Motor client and gets the
    database. On shutdown, it properly closes the connection.
    """
    db_manager.create_connection()
    print("Database connection established.")
    yield
    db_manager.close_connection()
    print("Database connection closed.")