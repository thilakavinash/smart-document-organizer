"""
DOCUMENTIQ

Native PDF Detection

Determines whether OCR is required.
"""

from __future__ import annotations

from app.core.pipeline.models.pdf import (
    PDFExtractionResult,
)

from .config import MIN_NATIVE_TEXT_LENGTH


class NativeTextDetector:
    """
    Determines whether the extracted native text
    is sufficient to skip OCR.
    """

    def should_use_native_text(
        self,
        result: PDFExtractionResult,
    ) -> bool:

        text = result.extracted_text.strip()

        if not text:
            return False

        if len(text) < MIN_NATIVE_TEXT_LENGTH:
            return False

        return True

    def requires_ocr(
        self,
        result: PDFExtractionResult,
    ) -> bool:

        return not self.should_use_native_text(
            result
        )
    def score_extraction(
    self,
    result: PDFExtractionResult,
) -> int:
   

     score = 0

     score += len(result.extracted_text)

     score += len(result.pages_with_text) * 100

     return score
    def estimate_confidence(
    self,
    result: PDFExtractionResult,
) -> float:
    
     length = len(result.extracted_text)

     if length > 5000:
        return 1.0

     if length > 2000:
        return 0.95

     if length > 1000:
        return 0.90

     if length > 500:
        return 0.80

     if length > 100:
        return 0.70

     return 0.50

def score_extraction(
    self,
    result: PDFExtractionResult,
) -> int:
    """
    Simple extraction quality score.
    """

    score = 0

    score += len(result.extracted_text)

    score += len(result.pages_with_text) * 100

    return score

def estimate_confidence(
    self,
    result: PDFExtractionResult,
) -> float:

    length = len(result.extracted_text)

    if length > 5000:
        return 1.0

    if length > 2000:
        return 0.95

    if length > 1000:
        return 0.90

    if length > 500:
        return 0.80

    if length > 100:
        return 0.70

    return 0.50
