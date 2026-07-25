"""
DOCUMENTIQ - Deskew

Corrects small document skew before OCR.
"""

from __future__ import annotations

import cv2
import numpy as np


def detect_skew_angle(
    image: np.ndarray,
) -> float:
    """
    Detect text skew angle.

    Parameters
    ----------
    image:
        Input BGR image.

    Returns
    -------
    float
        Estimated skew angle.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    _, binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU,
    )

    coordinates = np.column_stack(
        np.where(binary > 0)
    )

    if len(coordinates) == 0:
        return 0.0

    angle = cv2.minAreaRect(coordinates)[-1]

    if angle < -45:
        angle = 90 + angle

    return float(-angle)


def deskew_image(
    image: np.ndarray,
) -> tuple[np.ndarray, float]:
    """
    Correct image skew.

    Returns
    -------
    tuple
        (deskewed_image, skew_angle)
    """

    angle = detect_skew_angle(image)

    height, width = image.shape[:2]

    center = (
        width // 2,
        height // 2,
    )

    matrix = cv2.getRotationMatrix2D(
        center,
        angle,
        1.0,
    )

    corrected = cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )

    return corrected, angle