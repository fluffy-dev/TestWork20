from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from typing import List

class QuoteBase(BaseModel):
    """
    Base schema for a quote, containing common fields.

    Attributes:
        tags (List[str]): A list of tags associated with the quote.
        author (str): The name of the person who said the quote.
        quote (str): The text of the quote itself.
    """
    tags: List[str] = Field(..., example=["life", "love"])
    author: str = Field(..., min_length=1, example="Jane Austen")
    quote: str = Field(..., min_length=1)


class QuoteCreate(QuoteBase):
    """
    Schema used for creating a new quote within the application.

    This schema inherits from QuoteBase and is used internally when parsing
    and preparing a quote for database insertion. It includes the hash for
    uniqueness checks.

    Attributes:
        quote_hash (str): A unique hash generated from the author and quote text.
    """
    quote_hash: str

class QuoteForDB(QuoteCreate):
    """
    Represents the full document to be inserted into the database.

    Inherits from QuoteCreate and adds server-side fields like the
    creation timestamp.
    """
    added_at: datetime

class QuoteInDB(QuoteBase):
    """
    Schema representing a quote as it is stored in the database.

    This includes database-managed fields like `id` and `added_at`.

    Attributes:
        id (str): The unique identifier of the quote in MongoDB (ObjectId).
        added_at (datetime): The timestamp when the quote was added to the database.
    """
    id: str = Field(..., alias="_id")
    added_at: datetime

    class Config:
        """Pydantic model configuration."""
        from_attributes = True
        populate_by_name = True

    @classmethod
    @field_validator("id", mode="before")
    def convert_objectid_to_str(cls, v):
        """Converts MongoDB's ObjectId to a string."""
        if not isinstance(v, str):
            return str(v)
        return v


class ParseTaskResponse(BaseModel):
    """
    Response schema for the quote parsing task creation endpoint.

    Attributes:
        task_id (str): The ID of the created Celery task.
    """
    task_id: str