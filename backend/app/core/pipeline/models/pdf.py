"""
DOCUMENTIQ - PDF Processing Models

Models produced by the Native PDF Extraction module.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class PDFMetadata:
    """
    Metadata extracted from a PDF.
    """

    file_name: str = ""

    page_count: int = 0

    file_size: int = 0

    is_encrypted: bool = False

    has_native_text: bool = False

    language: str | None = None

    title: str | None = None

    author: str | None = None

    creator: str | None = None

    producer: str | None = None


@dataclass(slots=True)
class PDFExtractionResult:
    """
    Output of the Native PDF Extraction module.
    """

    extraction_engine: str = ""

    extracted_text: str = ""

    pages_with_text: list[int] = field(default_factory=list)

    requires_ocr: bool = False

    confidence: float = 1.0

    processing_time_ms: float = 0.0

    warnings: list[str] = field(default_factory=list)