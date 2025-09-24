from typing import List, Optional
from fastapi import APIRouter, Query, status
from src.quotes.schemas import ParseTaskResponse, QuoteInDB
from src.quotes.dependency.service import IQuotesService

router = APIRouter(prefix="/quotes", tags=["Quotes"])

@router.post(
    "/parse-task",
    response_model=ParseTaskResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create a background task to parse quotes",
)
def create_parse_task(
    service: IQuotesService,
    pages_to_parse: Optional[int] = Query(
        None,
        description="Number of pages to parse. If not provided, all pages are parsed.",
        gt=0,
    ),
):
    """Launches a Celery background task to scrape quotes.toscrape.com.

    Args:
        service (IQuotesService): The injected quotes service.
        pages_to_parse (Optional[int]): The number of pages to scrape.

    Returns:
        ParseTaskResponse: An object containing the ID of the dispatched task.
    """
    task_result = service.create_parsing_task(pages_to_parse=pages_to_parse)
    return ParseTaskResponse(task_id=task_result.id)


@router.get(
    "",
    response_model=List[QuoteInDB],
    summary="Get quotes from the database with pagination",
)
async def get_quotes(
    service: IQuotesService,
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
    skip: int = Query(0, ge=0, description="Number of quotes to skip."),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of quotes to return."),
):
    """Retrieves a paginated list of quotes stored in the database.

    Args:
        service (IQuotesService): The injected quotes service.
        author (Optional[str]): Filter quotes by author name.
        tag (Optional[str]): Filter quotes by a specific tag.
        skip (int): The number of records to skip for pagination.
        limit (int): The maximum number of records to return.

    Returns:
        List[QuoteInDB]: A list of quotes.
    """

    quotes = await service.get_quotes(author=author, tag=tag, skip=skip, limit=limit)
    return quotes