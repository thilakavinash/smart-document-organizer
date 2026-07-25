"""
DOCUMENTIQ - Image Resize

Resizes document images to improve OCR performance while
preserving the original aspect ratio.
"""

from __future__ import annotations
import cv2
import numpy as np

def resize_for_ocr(
    image: np.ndarray,
    min_width: int = 1200,
    max_width: int = 1800,
) -> np.ndarray:

    height, width = image.shape[:2]

    if width < min_width:
        scale = min_width / width

    elif width > max_width:
        scale = max_width / width

    else:
        return image

    return cv2.resize(
        image,
        (int(width * scale), int(height * scale)),
        interpolation=cv2.INTER_LINEAR,
    )