from fastapi import Depends
from typing import Annotated

from src.quotes.service import QuotesService

IQuotesService: type[QuotesService] = Annotated[QuotesService, Depends()]