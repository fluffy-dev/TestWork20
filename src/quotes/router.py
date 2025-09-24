from typing import List, Optional
from fastapi import APIRouter, Query, status
from src.quotes.schemas import ParseTaskResponse, QuoteInDB, TaskStatusResponse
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
    """
    Launches a Celery background task to scrape quotes.toscrape.com.

    Args:
        service: The injected quotes service.
        pages_to_parse: The number of pages to scrape.

    Returns:
        An object containing the ID of the dispatched task.
    """
    task_result = service.create_parsing_task(pages_to_parse=pages_to_parse)
    return ParseTaskResponse(task_id=task_result.id)


@router.get(
    "/parse-task/{task_id}",
    response_model=TaskStatusResponse,
    summary="Get the status of a parsing task",
)
def get_task_status(service: IQuotesService, task_id: str):
    """
    Retrieves the status of a background parsing task.

    Args:
        service: The injected quotes service.
        task_id: The ID of the task to check.

    Returns:
        An object with the current status and result of the task.
    """
    task_result = service.get_parsing_task_status(task_id)
    return TaskStatusResponse(
        task_id=task_id,
        status=task_result.status,
        result=task_result.result,
    )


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
    """
    Retrieves a paginated list of quotes stored in the database.

    Args:
        service: The injected quotes service.
        author: Filter quotes by author name.
        tag: Filter quotes by a specific tag.
        skip: The number of records to skip for pagination.
        limit: The maximum number of records to return.

    Returns:
        A list of quotes.
    """
    quotes = await service.get_quotes(author=author, tag=tag, skip=skip, limit=limit)
    return quotes