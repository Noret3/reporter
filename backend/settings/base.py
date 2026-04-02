from functools import cached_property
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    base_url: str = Field("/api")
    is_debug: bool = Field(True)

    postgres_user: str = Field("postgres")
    postgres_password: str = Field("postgres")
    postgres_host: str = Field("db")
    postgres_port: int = Field(5432)
    postgres_db: str = Field("reporter")

    redis_username: str | None = Field(None)
    redis_host_password: str = Field("")
    redis_host: str = Field("redis")
    redis_port: int = Field(6379)

    task_iq_queue: str = Field("main")

    @cached_property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://"
            f"{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}"
            f"/{self.postgres_db}"
        )

    def redis_url(self, db: str = "0") -> str:
        user_part = ""
        if self.redis_username:
            user_part += self.redis_username
        if self.redis_host_password:
            user_part += f":{self.redis_host_password}"
        if user_part:
            user_part += "@"

        return f"redis://{user_part}{self.redis_host}:{self.redis_port}/{db}"


SETTINGS = Settings()
BASE_DIR = Path(__file__).parent.parent
MEDIA_DIR = BASE_DIR / "media"

UPLOAD_DIR = MEDIA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

CACHE_DIR = MEDIA_DIR / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

RESULTS_DIR = MEDIA_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
