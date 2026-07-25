"""
DOCUMENTIQ - Brightness Detection

Computes document brightness metrics.

Higher values indicate brighter images.
"""

from __future__ import annotations

import cv2
import numpy as np


def calculate_brightness_score(
    image: np.ndarray,
) -> float:
    """
    Calculate average image brightness.

    Parameters
    ----------
    image:
        Input image in BGR format.

    Returns
    -------
    float
        Mean grayscale intensity (0-255).
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    return float(np.mean(gray))


def is_brightness_good(
    brightness: float,
    lower_threshold: float = 80.0,
    upper_threshold: float = 200.0,
) -> bool:
    """
    Determine whether brightness is acceptable.

    Parameters
    ----------
    brightness:
        Mean brightness.

    lower_threshold:
        Minimum acceptable brightness.

    upper_threshold:
        Maximum acceptable brightness.

    Returns
    -------
    bool
    """

    return lower_threshold <= brightness <= upper_threshold