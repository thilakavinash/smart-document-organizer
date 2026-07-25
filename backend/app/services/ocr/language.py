"""
DOCUMENTIQ

OCR Language Detection
"""

from __future__ import annotations

from app.core.pipeline.models.ocr import OCRResult


class OCRLanguageDetector:
    """
    Determines which language model should
    be used by the OCR engine.
    """

    DEFAULT_LANGUAGE = "en"

    def detect(
        self,
        result: OCRResult | None = None,
    ) -> str:

        # Placeholder.
        # Later:
        # - langdetect
        # - fastText
        # - Gemini
        # - User preference

        return self.DEFAULT_LANGUAGE