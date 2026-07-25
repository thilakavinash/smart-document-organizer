"""Centralized configuration loaded from environment variables (.env)."""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "Smart Document Organizer"
    ENVIRONMENT: str = "local"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite:///./storage/app.db"

    UPLOAD_DIR: str = "./uploads"
    PROCESSED_DIR: str = "./processed_documents"
    STORAGE_DIR: str = "./storage"

    MAX_UPLOAD_SIZE_MB: int = 500
    MAX_ZIP_UNCOMPRESSED_MB: int = 2000
    MAX_FILES_PER_ZIP: int = 20000

    ALLOWED_EXTENSIONS: str = ".pdf,.jpg,.jpeg,.png,.tiff,.tif,.bmp,.webp,.heic,.heif,.gif,.jpeg"
    
    DUPLICATE_TEXT_SIMILARITY_THRESHOLD: float = 0.95

    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    USE_EASYOCR: bool = False
    USE_SENTENCE_TRANSFORMERS: bool = False
    USE_SPACY: bool = False

    # --- LLM fallback (used only when rule-based classification confidence
    # is below LLM_CONFIDENCE_THRESHOLD - see app/ai_engine/llm/llm_classifier.py) ---
    # Switching providers is purely a config/env change; no application code
    # needs to change. Supported LLM_PROVIDER values: "claude", "openai", "gemini".
    LLM_ENABLED: bool = False
    LLM_PROVIDER: str = "claude"
    LLM_MODEL: str = "claude-sonnet-4-6"
    LLM_API_KEY: str = ""
    LLM_CONFIDENCE_THRESHOLD: float = 0.5
    LLM_TIMEOUT_SECONDS: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def allowed_extensions_list(self) -> list[str]:
        return [e.strip().lower() for e in self.ALLOWED_EXTENSIONS.split(",")]

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    def ensure_dirs(self):
        for d in (self.UPLOAD_DIR, self.PROCESSED_DIR, self.STORAGE_DIR):
            Path(d).mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_dirs()