"""Defines global exception handlers for the FastAPI application.

These handlers catch specific custom exceptions and return standardized
JSON error responses to the client, ensuring a consistent API error format.
"""
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette import status

from src.core.exceptions import ApplicationException


async def application_exception_handler(
    request: Request, exc: ApplicationException
) -> JSONResponse:
    """Handles any exception that inherits from ApplicationException.

    This provides a generic handler for application-specific errors, returning
    a 400 Bad Request status code by default.

    Args:
        request: The incoming request object.
        exc: The caught ApplicationException instance.

    Returns:
        A JSONResponse with a standardized error message.
    """
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message},
    )