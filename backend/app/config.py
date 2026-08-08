import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "LaserNest AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./lasernest.db")
    
    # File Storage
    STORAGE_PATH: str = os.getenv("STORAGE_PATH", os.path.abspath("./storage"))
    MODEL_PATH: str = os.getenv("MODEL_PATH", os.path.abspath("./models"))
    
    # Base URL for static/visualization assets
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
    CORS_ORIGINS: list[str] = ["*"]
    SECRET_KEY: str = os.getenv("SECRET_KEY", "lasernest-secret-key-production-prototype-2026")

    class Config:
        case_sensitive = True

settings = Settings()
