"""
DOCUMENTIQ

OCR Image Preprocessing

Prepares images for OCR engines.
"""

from __future__ import annotations

import cv2
import numpy as np

from app.core.logging.logger import get_logger

logger = get_logger(__name__)


class OCRPreprocessor:
    """
    Performs OCR-specific preprocessing.
    """

    def preprocess(
        self,
        image: np.ndarray,
    ) -> np.ndarray:

        logger.info("Preprocessing image for OCR")

        # Keep the original image
        processed = image.copy()

        h, w = processed.shape[:2]

        MAX_SIDE = 1800

        if max(h, w) > MAX_SIDE:

            scale = MAX_SIDE / max(h, w)

            processed = cv2.resize(
                processed,
                None,
                fx=scale,
                fy=scale,
                interpolation=cv2.INTER_AREA,
            )

        # Light denoising (better for EasyOCR)
        processed = cv2.fastNlMeansDenoisingColored(
            processed,
            None,
            10,
            10,
            7,
            21,
        )

        return processed