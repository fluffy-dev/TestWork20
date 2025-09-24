import logging.config

from fastapi import FastAPI

from src.core.exception_handlers import (
    application_exception_handler,
)
from src.core.exceptions import ApplicationException
from src.core.lifespan import lifespan
from src.router import api_router

logging.config.fileConfig('logging.conf', disable_existing_loggers=False)

app = FastAPI(
    title="Quotes Scraper API",
    version="1.0.0",
    description="An API to scrape and serve quotes from quotes.toscrape.com",
    lifespan=lifespan,
    exception_handlers={
        ApplicationException: application_exception_handler,
    },
)

app.include_router(api_router)