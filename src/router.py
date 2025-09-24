from fastapi import APIRouter

api_router = APIRouter(
    prefix="/api",
    tags=["api"]
)

@api_router.get("/health", tags=["Health Check"])
def health_check():
    """
    Simple health check endpoint to confirm the API is running.
    """
    return {"status": "healthy"}

v1_router = APIRouter(
    prefix="/v1",
    tags=["v1"]
)

# apps routers
from src.quotes.router import router as quotes_router

v1_router.include_router(quotes_router)

# apps routers

api_router.include_router(v1_router)
