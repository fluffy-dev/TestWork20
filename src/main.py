import logging.config
from fastapi import FastAPI
from src.core.lifespan import lifespan
from src.quotes.router import router as quotes_router

# Load logging configuration from the file
logging.config.fileConfig('logging.conf', disable_existing_loggers=False)

# Create the FastAPI app instance
app = FastAPI(
    title="Quotes Scraper API",
    version="1.0.0",
    description="An API to scrape and serve quotes from quotes.toscrape.com",
    lifespan=lifespan  # Register the lifespan context manager
)

# Include the API router from the quotes module
app.include_router(quotes_router)

@app.get("/health", tags=["Health Check"])
def health_check():
    """
    Simple health check endpoint to confirm the API is running.
    """
    return {"status": "healthy"}