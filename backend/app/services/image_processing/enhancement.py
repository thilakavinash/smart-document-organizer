"""
DOCUMENTIQ - Image Enhancement

Image enhancement pipeline for OCR.
"""

from __future__ import annotations

import cv2
import numpy as np


def apply_clahe(
    image: np.ndarray,
) -> np.ndarray:
    """
    Improve local contrast using CLAHE.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8),
    )

    return clahe.apply(gray)


def remove_noise(
    image: np.ndarray,
) -> np.ndarray:
    """
    Remove image noise while preserving edges.
    """

    return cv2.fastNlMeansDenoising(
        image,
        None,
        10,
        7,
        21,
    )


def sharpen(
    image: np.ndarray,
) -> np.ndarray:
    """
    Sharpen text edges.
    """

    kernel = np.array(
        [
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0],
        ],
        dtype=np.float32,
    )

    return cv2.filter2D(
        image,
        -1,
        kernel,
    )


def adaptive_threshold(
    image: np.ndarray,
) -> np.ndarray:
    """
    Adaptive thresholding for OCR.
    """

    return cv2.adaptiveThreshold(
        image,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        21,
        15,
    )


def enhance_for_ocr(
    image: np.ndarray,
) -> np.ndarray:
    """
    Complete OCR enhancement pipeline.
    """

    image = apply_clahe(image)

    image = remove_noise(image)

    image = sharpen(image)

    image = adaptive_threshold(image)

    return image