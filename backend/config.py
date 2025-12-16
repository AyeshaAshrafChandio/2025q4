import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Qdrant settings
    QDRANT_URL: Optional[str] = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_API_KEY: Optional[str] = os.getenv("QDRANT_API_KEY")

    # Neon Postgres settings
    DATABASE_URL: Optional[str] = os.getenv("NEON_DATABASE_URL")

    # OpenAI settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Application settings
    APP_NAME: str = "Physical AI Book RAG API"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()