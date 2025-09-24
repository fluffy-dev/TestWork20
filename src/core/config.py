from pydantic import Field, RedisDsn, MongoDsn
from pydantic_settings import BaseSettings

class RedisSettings(BaseSettings):
    """
    Configuration for the Redis connection.

    Attributes:
        host: The hostname of the Redis server.
        port: The port number for the Redis server.
    """
    host: str = Field(..., alias="REDIS_HOST")
    port: int = Field(..., alias="REDIS_PORT")

    @property
    def url(self) -> RedisDsn | str:
        """
        Constructs the full Redis connection URL.

        Returns:
            The Redis connection URL.
        """
        return f"redis://{self.host}:{self.port}/0"

class DatabaseSettings(BaseSettings):
    """
    Configuration for the MongoDB connection.

    Attributes:
        db_user: The username for database authentication.
        db_password: The password for database authentication.
        db_name: The name of the database.
        db_host: The hostname of the database server.
        db_port: The port number for the database server.
    """
    db_user: str = Field(..., alias="DB_USER")
    db_password: str = Field(..., alias="DB_PASSWORD")
    db_name: str = Field(..., alias="DB_NAME")
    db_host: str = Field(..., alias="DB_HOST")
    db_port: int = Field(..., alias="DB_PORT")

    @property
    def url(self) -> MongoDsn | str:
        """
        Constructs the full MongoDB connection URL.

        Returns:
            The MongoDB connection URL.
        """
        return f"mongodb://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?authSource=admin"

class QuotesSettings(BaseSettings):
    """
    Configuration specific to the quotes scraping functionality.

    Attributes:
        quotes_collection: The name of the MongoDB collection for quotes.
        base_url: The base URL for the website to be scraped.
        concurrent_requests: The number of concurrent requests for scraping.
    """
    quotes_collection: str = Field("quotes", alias="QUOTES_COLLECTION")
    base_url: str = Field("https://quotes.toscrape.com", alias="BASE_URL")
    concurrent_requests: int = Field(10, alias="CONCURRENT_REQUESTS")

redis_settings = RedisSettings()
database_settings = DatabaseSettings()
quotes_settings = QuotesSettings()
