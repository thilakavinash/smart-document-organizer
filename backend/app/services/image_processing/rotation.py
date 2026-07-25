"""
DOCUMENTIQ - Rotation Detection

Detects document rotation and optionally rotates the image
to the correct orientation.
"""

from __future__ import annotations

import cv2
import numpy as np


def detect_rotation_angle(
    image: np.ndarray,
) -> float:
    """
    Detect the skew/rotation angle of a document.

    Parameters
    ----------
    image:
        Input BGR image.

    Returns
    -------
    float
        Rotation angle in degrees.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    _, threshold = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU,
    )

    coordinates = np.column_stack(
        np.where(threshold > 0)
    )

    if len(coordinates) == 0:
        return 0.0

    angle = cv2.minAreaRect(coordinates)[-1]

    if angle < -45:
        angle = 90 + angle

    return float(-angle)


def rotate_image(
    image: np.ndarray,
    angle: float,
) -> np.ndarray:
    """
    Rotate an image by the specified angle.

    Parameters
    ----------
    image:
        Input BGR image.

    angle:
        Rotation angle.

    Returns
    -------
    np.ndarray
        Rotated image.
    """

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

    return cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def auto_rotate(
    image: np.ndarray,
) -> tuple[np.ndarray, float]:
    """
    Automatically detect and correct document rotation.

    Returns
    -------
    tuple
        (rotated_image, detected_angle)
    """

    angle = detect_rotation_angle(image)

    rotated = rotate_image(
        image,
        angle,
    )

    return rotated, angle