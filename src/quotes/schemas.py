from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from typing import List, Any

class QuoteBase(BaseModel):
    """
    Base schema for a quote, containing common fields.

    Attributes:
        tags: A list of tags associated with the quote.
        author: The name of the person who said the quote.
        quote: The text of the quote itself.
    """
    tags: List[str] = Field(..., example=["life", "love"], description="A list of tags associated with the quote.")
    author: str = Field(..., min_length=1, example="Jane Austen", description="The author of the quote.")
    quote: str = Field(..., min_length=1, description="The text of the quote.")


class QuoteCreate(QuoteBase):
    """
    Schema used for creating a new quote within the application.

    This schema inherits from QuoteBase and is used internally when parsing
    and preparing a quote for database insertion. It includes the hash for
    uniqueness checks.

    Attributes:
        quote_hash: A unique hash generated from the author and quote text.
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
        id: The unique identifier of the quote in MongoDB (ObjectId).
        added_at: The timestamp when the quote was added to the database.
    """
    id: str = Field(..., alias="_id", description="The unique ID of the quote.")
    added_at: datetime = Field(..., description="The timestamp when the quote was added.")

    class Config:
        """Pydantic model configuration."""
        from_attributes = True
        populate_by_name = True

    @field_validator("id", mode="before")
    @classmethod
    def convert_objectid_to_str(cls, v):
        """
        Converts MongoDB's ObjectId to a string.

        Args:
            v: The value to be converted.

        Returns:
            The string representation of the ObjectId.
        """
        if not isinstance(v, str):
            return str(v)
        return v


class ParseTaskResponse(BaseModel):
    """
    Response schema for the quote parsing task creation endpoint.

    Attributes:
        task_id: The ID of the created Celery task.
    """
    task_id: str = Field(..., description="The ID of the background parsing task.")


class TaskStatusResponse(BaseModel):
    """
    Response schema for the status of a background task.

    Attributes:
        task_id: The ID of the Celery task.
        status: The current state of the task.
        result: The result of the task if it has completed.
    """
    task_id: str = Field(..., description="The ID of the background task.")
    status: str = Field(..., description="The current status of the task.")
    result: Any = Field(None, description="The result of the task, if available.")