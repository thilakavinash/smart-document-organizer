"""Centralized configuration loaded from environment variables (.env)."""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "Smart Document Organizer"
    ENVIRONMENT: str = "local"
    DEBUG: bool = True
    PROCESSED_DIR: str = "./processed_documents"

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
    # If False (default), the LLM's own confidence can never lower the score
    # below what the rule-based classifier already had - a document won't
    # look "less confident" to a user just because the LLM fallback ran.
    # If True, the LLM's self-reported confidence always wins outright.
    LLM_ALLOW_CONFIDENCE_DOWNGRADE: bool = False
    LLM_MAX_CONCURRENT_REQUESTS: int = 2
    LLM_MAX_RETRIES: int = 3
    LLM_RETRY_BACKOFF_BASE_SECONDS: float = 2.0
    LLM_RETRY_BACKOFF_MAX_SECONDS: float = 30.0
    LLM_QUEUE_WAIT_TIMEOUT_SECONDS: float = 120.0

    # --- Vision LLM fallback (used only when OCR itself appears to have
    # failed - see _run_vision_fallback() in app/ai_engine/ocr/ocr_service.py.
    # Triggered by OCR confidence/text-length, not by rule-based
    # classification confidence, since vision exists to recover documents
    # OCR couldn't read at all.
    # Timeout/concurrency/retry behavior is intentionally NOT duplicated
    # here - Vision reuses LLM_TIMEOUT_SECONDS, LLM_MAX_CONCURRENT_REQUESTS,
    # LLM_MAX_RETRIES, LLM_RETRY_BACKOFF_BASE_SECONDS, and
    # LLM_RETRY_BACKOFF_MAX_SECONDS from the existing LLM Request Manager
    # settings above, since there's no technical reason for Vision calls to
    # have different request-handling behavior than text LLM calls. ---
    LLM_VISION_ENABLED: bool = False
    LLM_VISION_PROVIDER: str = "claude"
    LLM_VISION_MODEL: str = "claude-sonnet-4-6"
    LLM_VISION_API_KEY: str = ""
    # OCR confidence scale is 0.0-1.0 (see _ocr_image() in ocr_service.py) -
    # NOT 0-100. Below this, OCR is considered to have likely failed.
    LLM_VISION_OCR_CONFIDENCE_THRESHOLD: float = 0.35
    # If OCR extracted fewer words than this, treat it as a failure
    # regardless of reported confidence.
    LLM_VISION_MIN_TEXT_LENGTH: int = 20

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