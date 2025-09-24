from typing import List, Optional
from celery.result import AsyncResult

from src.quotes.dependency.repository import IQuotesRepository
from src.quotes.schemas import QuoteInDB
from src.quotes.tasks import parse_quotes_task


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

        """
        self._repository = repository

    async def get_quotes(
        self, author: Optional[str] = None,
            tag: Optional[str] = None,
            skip: int = 0,
            limit: int = 10,
    ) -> List[QuoteInDB]:
        """Retrieves quotes with optional filtering and pagination.

        Args:
            author (Optional[str]): The author's name to filter by.
            tag (Optional[str]): The tag to filter by.
            skip (int): The number of quotes to skip.
            limit (int): The maximum number of quotes to return.

        Returns:
            List[QuoteInDB]: A list of quote objects matching the criteria.
        """
        return await self._repository.find_by(author=author, tag=tag, skip=skip, limit=limit)

    def create_parsing_task(self, pages_to_parse: Optional[int] = None) -> AsyncResult:
        """Dispatches a background task to parse and save quotes.

        Args:
            pages_to_parse (Optional[int]): The number of pages to scrape.
                                             If None, all pages are scraped.

        Returns:
            AsyncResult: A Celery object representing the asynchronous task.
        """
        task_result = parse_quotes_task.delay(pages_to_parse=pages_to_parse)
        return task_result