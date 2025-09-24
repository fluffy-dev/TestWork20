import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.database.database import db_manager

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages the application's startup and shutdown events.

    This context manager is used by FastAPI to handle resource allocation and
    deallocation. On application startup, it establishes the database
    connection. On shutdown, it ensures the connection is properly closed.

    Args:
        app: The FastAPI application instance.

    Yields:
        Control back to the application to run.
    """
    logger.info("Application startup: Establishing database connection...")
    await db_manager.create_connection()
    logger.info("Database connection established.")
    yield
    logger.info("Application shutdown: Closing database connection...")
    await db_manager.close_connection()
    logger.info("Database connection closed.")