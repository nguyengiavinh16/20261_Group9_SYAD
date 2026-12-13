import base64
import hashlib
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "sqlite:///./data/handmade_shop.db"
    APP_SECRET_KEY: str = "handmade-shop-dev-secret-change-in-production"
    ENCRYPTION_KEY: str = ""
    UPLOAD_DIR: str = "./uploads"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    COOKIE_SECURE: bool = False
    FRONTEND_BASE_URL: str = "http://localhost:5173"
    DEFAULT_PAGE_SIZE: int = 8
    BEST_SELLER_LIMIT: int = 5
    TOKEN_EXPIRY_MINUTES: int = 30
    MAX_RETRY_ATTEMPTS: int = 3

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def fernet_key(self) -> bytes:
        if self.ENCRYPTION_KEY:
            return self.ENCRYPTION_KEY.encode("utf-8")
        digest = hashlib.sha256(self.APP_SECRET_KEY.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest)

    def ensure_directories(self) -> None:
        Path("./data").mkdir(parents=True, exist_ok=True)
        Path(self.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
        (Path(self.UPLOAD_DIR) / "seed").mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
