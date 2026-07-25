
"""
DOCUMENTIQ

Primary OCR Engine

Uses PaddleOCR.
"""

from __future__ import annotations

import cv2
import numpy as np
from paddleocr import PaddleOCR
from time import perf_counter
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


class PaddleOCREngine:
    """
    Wrapper around PaddleOCR.
    """
    _engines: dict[str, PaddleOCR] = {}

    
    def extract(self, image, language="en"):
        if language not in PaddleOCREngine._engines:
            PaddleOCREngine._engines[language] = PaddleOCR(
                lang=language,
                use_angle_cls=False,
                enable_mkldnn=True,
                cpu_threads=4,
            )

        result = PaddleOCREngine._engines[language].ocr(image)

        return result