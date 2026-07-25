"""
Duplicate Detector
-------------------
Layer 1 (always on): SHA256 hash of raw file bytes - catches exact duplicate files.
Layer 2 (always on): file size as a quick pre-filter.
Layer 3 (best-effort): text similarity via difflib on extracted OCR text - catches
  re-scans/re-saves of the same document that aren't byte-identical (different
  compression, re-exported PDF, etc).
"""
import hashlib
from difflib import SequenceMatcher
from pathlib import Path

from app.config import settings


def compute_file_hash(file_path: str) -> str:
    """SHA256 of raw file bytes."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def get_file_size(file_path: str) -> int:
    return Path(file_path).stat().st_size


def text_similarity(text_a: str, text_b: str) -> float:
    """Ratio between 0.0 and 1.0. Truncate long texts for speed - first 5000 chars is plenty
    to detect near-duplicate documents without comparing entire large files char-by-char."""
    if not text_a or not text_b:
        return 0.0
    a = text_a[:5000]
    b = text_b[:5000]
    return SequenceMatcher(None, a, b).ratio()


def find_duplicate(
    new_hash: str,
    new_text: str,
    existing_documents: list[dict],
) -> dict | None:
    """
    existing_documents: list of {"id": int, "sha256_hash": str, "extracted_text": str}
    Returns the matching existing document dict if a duplicate is found, else None.
    """
    # Exact hash match - fastest, highest confidence
    for doc in existing_documents:
        if doc.get("sha256_hash") == new_hash:
            return doc

    # Text similarity fallback - catches re-saved/re-scanned copies
    threshold = settings.DUPLICATE_TEXT_SIMILARITY_THRESHOLD
    for doc in existing_documents:
        existing_text = doc.get("extracted_text") or ""
        if not existing_text or not new_text:
            continue
        similarity = text_similarity(new_text, existing_text)
        if similarity >= threshold:
            return doc

    return None