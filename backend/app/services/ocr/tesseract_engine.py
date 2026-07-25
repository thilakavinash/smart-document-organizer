"""
DOCUMENTIQ

Fallback OCR Engine

Uses Tesseract OCR when PaddleOCR
confidence is too low.
"""

from __future__ import annotations

import cv2
import numpy as np
import pytesseract

from app.core.logging.logger import get_logger

from .config import (
    TESSERACT_LANGUAGE,
    TESSERACT_PSM,
    TESSERACT_OEM,
)

logger = get_logger(__name__)


class TesseractOCREngine:
    """
    Thin wrapper around Tesseract OCR.

    Returns raw OCR output.
    """

    def extract(
        self,
        image: np.ndarray,
        language: str | None = None,
    ):

        language = language or TESSERACT_LANGUAGE

        logger.info(
            "Running Tesseract (%s)",
            language,
        )

        rgb = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB,
        )

        config = (
            f"--oem {TESSERACT_OEM} "
            f"--psm {TESSERACT_PSM}"
        )

        return pytesseract.image_to_data(
            rgb,
            lang=language,
            config=config,
            output_type=pytesseract.Output.DICT,
        )