from typing import List, Optional
from celery.result import AsyncResult

from src.quotes.dependency.repository import IQuotesRepository
from src.quotes.schemas import QuoteInDB
from src.quotes.tasks import parse_quotes_task
from src.core.celery_app import celery_app


class QuotesService:
    """
    Service layer containing the business logic for managing quotes.

    This service orchestrates operations by interacting with the repository
    layer for data access and the task queue for background jobs. It remains
    decoupled from the specific implementations of these components.
    """

    def __init__(self, repository: IQuotesRepository):
        """
        Initializes the service with a data repository.

        The repository is injected, adhering to the Dependency Inversion
        Principle. The service depends on the abstract interface, not a
        concrete implementation.

        Args:
            repository: An object that conforms to the IQuotesRepository interface.
        """
        self._repository = repository

    async def get_quotes(
        self, author: Optional[str] = None,
            tag: Optional[str] = None,
            skip: int = 0,
            limit: int = 10,
    ) -> List[QuoteInDB]:
        """
        Retrieves quotes with optional filtering and pagination.

        Args:
            author: The author's name to filter by.
            tag: The tag to filter by.
            skip: The number of quotes to skip.
            limit: The maximum number of quotes to return.

        Returns:
            A list of quote objects matching the criteria.
        """
        return await self._repository.find_by(author=author, tag=tag, skip=skip, limit=limit)

    def create_parsing_task(self, pages_to_parse: Optional[int] = None) -> AsyncResult:
        """
        Dispatches a background task to parse and save quotes.

        Args:
            pages_to_parse: The number of pages to scrape.
                                             If None, all pages are scraped.

        Returns:
            A Celery object representing the asynchronous task.
        """
        task_result = parse_quotes_task.delay(pages_to_parse=pages_to_parse)
        return task_result

    def get_parsing_task_status(self, task_id: str) -> AsyncResult:
        """
        Retrieves the status and result of a background parsing task.

        Args:
            task_id: The unique identifier for the Celery task.

        Returns:
            An AsyncResult instance containing the task's state and metadata.
        """
        return AsyncResult(task_id, app=celery_app)