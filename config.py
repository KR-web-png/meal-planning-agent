"""Application configuration management."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Pollinations.ai Configuration (accessing Gemini)
    gemini_api_key: str = ""  # REQUIRED: Set in .env file
    gemini_model: str = "gemini"  # Model name for Pollinations.ai
    gemini_timeout: int = 120
    
    # ChromaDB Configuration
    chroma_persist_directory: str = "./data/chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Application Configuration
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_url: str = "http://localhost:8000"  # Base URL for generating links
    log_level: str = "INFO"
    
    # RAG Configuration
    retrieval_top_k: int = 5
    
    # Google Calendar Configuration
    google_calendar_enabled: bool = True  # Now enabled
    google_api_key: str = "AIzaSyAFfgCaFBJ3q1t9ohrJ6BrB7iMIV4vu0xo"  # Limited functionality
    google_credentials_path: str = "credentials.json"
    google_token_path: str = "token.json"
    
    # Notification Configuration
    notifications_enabled: bool = True
    notification_type: str = "console"  # console, email, browser
    default_prep_times: dict = {
        "breakfast": 20,
        "lunch": 30,
        "dinner": 45
    }
    
    # Uber Eats Configuration
    uber_eats_enabled: bool = True
    uber_eats_base_url: str = "https://www.ubereats.com/search"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra environment variables
    )


# Global settings instance
settings = Settings()
