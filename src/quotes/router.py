from typing import List, Annotated, Optional

from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.core.db import get_db
from src.quotes.repository import AbstractQuotesRepository, MongoQuotesRepository
from src.quotes.schemas import ParseTaskResponse, QuoteInDB
from src.quotes.service import QuotesService

# Create an APIRouter instance for this module
router = APIRouter(prefix="/api/v1", tags=["Quotes"])


# --- Dependency Injection Providers ---

def get_quotes_repository(
    db: Annotated[AsyncIOMotorDatabase, Depends(get_db)]
) -> AbstractQuotesRepository:
    """
    Dependency provider for the quotes repository.

    This function is a FastAPI dependency that creates and returns an instance
    of MongoQuotesRepository, injecting the database connection. Using this
    ensures that any route needing the repository gets a valid instance.

    Args:
        db (AsyncIOMotorDatabase): The database session dependency.

    Returns:
        AbstractQuotesRepository: A concrete implementation of the repository.
    """
    return MongoQuotesRepository(db)


def get_quotes_service(
    repository: Annotated[AbstractQuotesRepository, Depends(get_quotes_repository)]
) -> QuotesService:
    """
    Dependency provider for the quotes service.

    This function depends on the repository provider, creating an instance
    of QuotesService. This chains the dependencies, so a route can simply
    ask for the service, and FastAPI will resolve the entire chain (db -> repo -> service).

    Args:
        repository (AbstractQuotesRepository): The repository dependency.

    Returns:
        QuotesService: An instance of the quotes service.
    """
    return QuotesService(repository)


# --- API Endpoints ---

@router.post(
    "/parse-quotes-task",
    response_model=ParseTaskResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create a background task to parse quotes",
)
def create_parse_task(
    service: Annotated[QuotesService, Depends(get_quotes_service)]
):
    """
    Launches a Celery background task to scrape quotes.toscrape.com.

    This endpoint immediately returns a task ID without waiting for the
    scraping to complete. The client can use this ID to check the task's
    status if needed (though that is not part of this project's scope).

    Returns:
        ParseTaskResponse: An object containing the ID of the dispatched task.
    """
    task_result = service.create_parsing_task()
    return ParseTaskResponse(task_id=task_result.id)


@router.get(
    "/quotes",
    response_model=List[QuoteInDB],
    summary="Get quotes from the database",
)
async def get_quotes(
    service: Annotated[QuotesService, Depends(get_quotes_service)],
    author: Optional[str] = Query(
        None,
        description="Filter quotes by author name (case-insensitive).",
        example="Albert Einstein",
    ),
    tag: Optional[str] = Query(
        None,
        description="Filter quotes by a specific tag (case-insensitive).",
        example="life",
    ),
):
    """
    Retrieves a list of quotes stored in the database.

    The results can be filtered by providing an 'author' and/or a 'tag'
    in the query parameters. If no filters are provided, it returns all quotes.
    If no quotes match the filter, it returns an empty list `[]` with a
    `200 OK` status, as per our requirements.
    """
    quotes = await service.get_quotes(author=author, tag=tag)
    return quotes