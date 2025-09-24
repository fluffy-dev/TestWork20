from fastapi import Depends
from typing import Annotated

from src.quotes.repository import QuotesRepository

IQuotesRepository: type[QuotesRepository] = Annotated[QuotesRepository, Depends()]