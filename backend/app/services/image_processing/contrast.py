"""
DOCUMENTIQ - Contrast Detection

Computes image contrast metrics.
"""

from __future__ import annotations

import cv2
import numpy as np


def calculate_contrast_score(
    image: np.ndarray,
) -> float:
    """
    Calculate image contrast using the standard deviation
    of grayscale intensity.

    Parameters
    ----------
    image:
        Input BGR image.

    Returns
    -------
    float
        Contrast score.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    return float(np.std(gray))


def is_contrast_good(
    contrast: float,
    threshold: float = 40.0,
) -> bool:
    """
    Determine whether contrast is acceptable.
    """

    return contrast >= threshold