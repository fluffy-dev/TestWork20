from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    quotes_collection: str = Field("quotes", alias="QUOTES_COLLECTION")

    #parsing
    base_url: str = Field("https://quotes.toscrape.com", alias="BASE_URL")
    concurrent_requests: int = Field(10, alias="CONCURRENT_REQUESTS")

settings = Settings()