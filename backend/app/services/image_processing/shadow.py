"""
DOCUMENTIQ - Shadow Detection

Detects shadows and uneven illumination in document images.
"""

from __future__ import annotations

import cv2
import numpy as np


def calculate_shadow_score(
    image: np.ndarray,
) -> float:
    """
    Estimate shadow severity.

    Lower values indicate more uniform illumination.

    Parameters
    ----------
    image:
        Input BGR image.

    Returns
    -------
    float
        Shadow score.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    blurred = cv2.GaussianBlur(
        gray,
        (51, 51),
        0,
    )

    difference = cv2.absdiff(
        gray,
        blurred,
    )

    return float(np.mean(difference))


def has_shadow(
    shadow_score: float,
    threshold: float = 20.0,
) -> bool:
    """
    Determine whether the document contains shadows.

    Parameters
    ----------
    shadow_score:
        Shadow score.

    threshold:
        Maximum acceptable shadow score.

    Returns
    -------
    bool
    """

    return shadow_score > threshold