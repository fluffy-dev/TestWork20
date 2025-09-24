"""Defines custom, application-specific exceptions.

This module provides a structured way to handle errors throughout the application
by defining a base exception class and specific exceptions for different error
scenarios, such as database or scraping issues.
"""

class ApplicationException(Exception):
    """Base exception class for this application."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class DBConnectionNotEstablishedError(ApplicationException):
    """Raised when a database operation is attempted before a connection is ready."""
    def __init__(self, message: str = "Database connection has not been established."):
        super().__init__(message)


class ScrapingError(ApplicationException):
    """Raised when an error occurs during the web scraping process."""
    def __init__(self, message: str = "An error occurred while scraping the target website."):
        super().__init__(message)