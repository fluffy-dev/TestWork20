import abc
from typing import List, Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from src.quotes.schemas import QuoteCreate, QuoteInDB

# Define the collection name as a constant
QUOTES_COLLECTION = "quotes"


class AbstractQuotesRepository(abc.ABC):
    """
    Abstract base class for a quotes repository.

    This class defines the interface that any quote repository implementation
    must adhere to. It ensures that the service layer remains decoupled from
    the specific database technology.
    """

    @abc.abstractmethod
    async def add_many(self, quotes_data: List[QuoteCreate]) -> None:
        """
        Adds multiple new quotes to the repository.

        Args:
            quotes_data (List[QuoteCreate]): A list of quote data transfer objects.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError

    @abc.abstractmethod
    async def find_by(
            self, author: Optional[str] = None, tag: Optional[str] = None
    ) -> List[QuoteInDB]:
        """
        Finds quotes based on an author and/or a tag.

        Args:
            author (Optional[str]): The author's name to filter by.
            tag (Optional[str]): The tag to filter by.

        Returns:
            List[QuoteInDB]: A list of quotes matching the criteria.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError


class MongoQuotesRepository(AbstractQuotesRepository):
    """
    A MongoDB implementation of the quotes repository.

    This class handles all database operations for quotes using the 'motor'
    async driver for MongoDB.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        """
        Initializes the repository with a database connection.

        Args:
            db (AsyncIOMotorDatabase): An active Motor database instance, which
                will be injected by the dependency management system.
        """
        self._collection = db[QUOTES_COLLECTION]

    async def add_many(self, quotes_data: List[QuoteCreate]) -> None:
        """
        Efficiently adds multiple quotes to the MongoDB collection.

        This implementation first identifies which quotes are already present
        in the database by checking their unique hashes. It then inserts only
        the new, non-duplicate quotes in a single batch operation.
        """
        if not quotes_data:
            return

        # 1. Get all hashes from the incoming data
        incoming_hashes = {q.quote_hash for q in quotes_data}

        # 2. Find which of these hashes already exist in the database
        cursor = self._collection.find(
            {"quote_hash": {"$in": list(incoming_hashes)}},
            {"_id": 0, "quote_hash": 1},
        )
        existing_hashes = {doc["quote_hash"] async for doc in cursor}

        # 3. Determine which quotes are new
        new_quotes = [
            q for q in quotes_data if q.quote_hash not in existing_hashes
        ]

        # 4. If there are new quotes, insert them in a single batch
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