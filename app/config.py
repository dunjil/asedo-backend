from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"

    # JWT Settings
    secret_key: str = "your-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # CORS
    frontend_url: str = "http://localhost:3000"

    @property
    def cors_origins(self) -> List[str]:
        """Parse FRONTEND_URL as comma-separated list of origins"""
        return [origin.strip() for origin in self.frontend_url.split(",")]

    # File Upload
    upload_dir: str = "uploads"
    max_upload_size: int = 5 * 1024 * 1024  # 5MB
    allowed_extensions: set = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

    # Resend API
    resend_api_key: str = ""

    # Environment
    environment: str = "development"

    class Config:
        # Always try to load .env file from current directory
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
