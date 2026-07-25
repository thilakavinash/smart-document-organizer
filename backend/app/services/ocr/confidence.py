"""
DOCUMENTIQ

OCR Confidence Estimation
"""

from __future__ import annotations

from app.core.pipeline.models.ocr import OCRResult


class OCRConfidenceEstimator:
    """
    Calculates OCR confidence for the entire document.
    """

    def calculate(
        self,
        result: OCRResult,
    ) -> float:

        total_score = 0.0
        total_weight = 0

        for page in result.pages:
            for line in page.lines:
                for word in line.words:

                    text = word.text.strip()

                    if len(text) < 2:
                        continue

                    weight = len(text)

                    total_score += word.confidence * weight
                    total_weight += weight

        if total_weight == 0:
            return 0.0

        return round(
            total_score / total_weight,
            4,
        )