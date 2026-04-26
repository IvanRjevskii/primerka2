from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "КЦтон_2026"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./kcton.db"
    
    # Data
    DATA_DIR: str = "./data"
    
    # ML
    PROPHET_LOGGING_LEVEL: str = "ERROR"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
