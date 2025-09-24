from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    quotes_collection: str = Field("quotes", alias="QUOTES_COLLECTION")

settings = Settings()