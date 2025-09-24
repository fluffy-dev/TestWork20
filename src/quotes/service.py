from typing import List, Optional
from celery.result import AsyncResult

from src.quotes.repository import AbstractQuotesRepository
from src.quotes.schemas import QuoteInDB
from src.quotes.tasks import parse_quotes_task


class QuotesService:
    """
    Service layer containing the business logic for managing quotes.

    This service orchestrates operations by interacting with the repository
    layer for data access and the task queue for background jobs. It remains
    decoupled from the specific implementations of these components.
    """

    def __init__(self, repository: AbstractQuotesRepository):
        """
        Initializes the service with a data repository.

        The repository is injected, adhering to the Dependency Inversion
        Principle. The service depends on the abstract interface, not a
        concrete implementation.

        Args:
            repository (AbstractQuotesRepository): An instance of a class that
                implements the quotes repository interface.
        """
        self._repository = repository

    async def get_quotes(
        self, author: Optional[str] = None, tag: Optional[str] = None
    ) -> List[QuoteInDB]:
        """
        Retrieves quotes based on optional filtering criteria.

        This method delegates the data retrieval directly to the repository.
        Based on our earlier decision, it will return an empty list if no
        quotes match the criteria, which the repository handles by default.

        Args:
            author (Optional[str]): The author's name to filter by.
            tag (Optional[str]): The tag to filter by.

        Returns:
            List[QuoteInDB]: A list of quote objects matching the criteria.
        """
        return await self._repository.find_by(author=author, tag=tag)

    def create_parsing_task(self) -> AsyncResult:
        """
        Dispatches a background task to parse and save quotes.

        This method triggers the Celery task defined in `src/quotes/tasks.py`.
        It does not wait for the task to complete but immediately returns
        the task's result object, which contains the task ID.

        Returns:
            AsyncResult: A Celery object representing the asynchronous task,
                         from which the task_id can be retrieved.
        """
        task_result = parse_quotes_task.delay()
        return task_result