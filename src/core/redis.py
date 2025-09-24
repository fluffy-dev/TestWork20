from pydantic_settings import BaseSettings
from pydantic import Field, RedisDsn


class Settings(BaseSettings):
    host: str = Field(..., alias="REDIS_HOST")
    port: int = Field(..., alias="REDIS_PORT")

    @property
    def url(self) -> RedisDsn | str:
        return f"redis://{self.host}:{self.port}/0"

settings = Settings()