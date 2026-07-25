

"""
Blur Detection

Computes image blur using the variance of the Laplacian.
"""

from __future__ import annotations

import cv2
import numpy as np


def calculate_blur_score(
    image: np.ndarray,
) -> float:
    """
    Calculate blur score using Laplacian variance.

    Higher score = sharper image.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    return float(
        cv2.Laplacian(
            gray,
            cv2.CV_64F,
        ).var()
    )