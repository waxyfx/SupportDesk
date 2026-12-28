import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "DATABASE_URL", "postgresql+psycopg://supportdesk:supportdesk@localhost:5432/supportdesk"
    )
    jwt_secret: str = os.getenv("JWT_SECRET", "")
    access_token_minutes: int = int(os.getenv("ACCESS_TOKEN_MINUTES", "15"))
    refresh_token_days: int = int(os.getenv("REFRESH_TOKEN_DAYS", "7"))
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500")


settings = Settings()


def validate_settings():
    if len(settings.jwt_secret.encode()) < 32 or settings.jwt_secret.startswith("replace-"):
        raise RuntimeError("Set JWT_SECRET to a random secret of at least 32 bytes")
    if settings.access_token_minutes < 1 or settings.refresh_token_days < 1:
        raise RuntimeError("Token lifetimes must be positive")
