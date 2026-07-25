"""Validates uploaded files before they enter the pipeline."""
from pathlib import Path
from fastapi import UploadFile
from app.config import settings


def is_allowed_extension(filename: str) -> bool:
    from pathlib import Path
    allowed = {".pdf", ".jpg", ".jpeg", ".png", ".tiff", ".tif",
               ".bmp", ".webp", ".heic", ".heif", ".gif"}
    return Path(filename).suffix.lower() in allowed


def validate_upload(file: UploadFile) -> tuple[bool, str | None]:
    if not is_allowed_extension(file.filename):
        return False, f"Unsupported file type: {Path(file.filename).suffix}"
    return True, None