from typing import List, Optional


from src.core.database.session import ISession
from src.quotes.schemas import QuoteForDB, QuoteInDB
from src.quotes.settings import settings as quotes_settings


class QuotesRepository:
    """Handles all database operations related to quotes.

    This class provides an abstraction layer for the database, encapsulating
    all the logic for querying and persisting quote data in MongoDB. It uses
    the 'motor' async driver for non-blocking database operations.
    """

    def __init__(self, session: ISession):
        """Initializes the repository with a database session.

        Args:
            session: An active Motor database session.
        """
        self._collection = session[quotes_settings.quotes_collection]

    async def add_many(self, quotes_data: List[QuoteForDB]) -> None:
        """Efficiently adds multiple quotes to the database.

        This method avoids inserting duplicate quotes by first checking for
        the existence of quote hashes. It then performs a single bulk insert
        operation for all new quotes, which is highly efficient.

        Args:
            quotes_data: A list of quote objects to be stored.
        """
        if not quotes_data:
            return

        incoming_hashes = {q.quote_hash for q in quotes_data}

        cursor = self._collection.find(
            {"quote_hash": {"$in": list(incoming_hashes)}},
            {"_id": 0, "quote_hash": 1},
        )
        existing_hashes = {doc["quote_hash"] async for doc in cursor}

        new_quotes = [q for q in quotes_data if q.quote_hash not in existing_hashes]

        if new_quotes:
            documents = [quote.model_dump() for quote in new_quotes]
            await self._collection.insert_many(documents)

    async def find_by(
            self,
            author: Optional[str] = None,
            tag: Optional[str] = None,
            skip: int = 0,
            limit: int = 10,
    ) -> List[QuoteInDB]:
        """Finds quotes with optional filters and pagination.

        This method constructs a dynamic query based on the provided author
        and/or tag. It supports case-insensitive matching and uses `skip` and
        `limit` for efficient pagination of the results.

        Args:
            author: An optional author name to filter by (case-insensitive).
            tag: An optional tag to filter by (case-insensitive).
            skip: The number of documents to skip for pagination.
            limit: The maximum number of documents to return.

        Returns:
            A list of quotes that match the given criteria.
        """
        query = {}
        if author:
            query["author"] = {"$regex": f"^{author}$", "$options": "i"}
        if tag:
            query["tags"] = {"$regex": f"^{tag}$", "$options": "i"}

        cursor = self._collection.find(query).skip(skip).limit(limit)

        return [QuoteInDB(**doc) async for doc in cursor]