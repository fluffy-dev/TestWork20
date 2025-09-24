from typing import List, Optional

from src.core.database.session import ISession
from src.quotes.schemas import QuoteForDB, QuoteInDB
from src.quotes.settings import settings as quotes_settings


class QuotesRepository:
    """
    A MongoDB implementation of the quotes repository.

    This class handles all database operations for quotes using the 'motor'
    async driver for MongoDB.
    """

    def __init__(self, session: ISession):
        """
        Initializes the repository with a database connection.
        """
        self._collection = session[quotes_settings.quotes_collection]

    async def add_many(self, quotes_data: List[QuoteForDB]) -> None:
        """
        Efficiently adds multiple quotes to the MongoDB collection.

        This implementation first identifies which quotes are already present
        in the database by checking their unique hashes. It then inserts only
        the new, non-duplicate quotes in a single batch operation.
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
            self, author: Optional[str] = None, tag: Optional[str] = None
    ) -> List[QuoteInDB]:
        """
        Finds quotes in the MongoDB collection by author and/or tag.

        The method constructs a query dynamically based on the provided
        arguments. If no arguments are given, it will return all quotes.
        """
        query = {}
        if author:
            # Add case-insensitive search for author using regex
            query["author"] = {"$regex": f"^{author}$", "$options": "i"}
        if tag:
            # MongoDB can query for elements within an array directly
            query["tags"] = {"$regex": f"^{tag}$", "$options": "i"}

        cursor = self._collection.find(query)

        # Asynchronously iterate and parse documents into Pydantic models
        return [QuoteInDB(**doc) async for doc in cursor]