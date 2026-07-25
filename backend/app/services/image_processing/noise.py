"""
DOCUMENTIQ - Noise Detection

Measures image noise using the variance of the Laplacian residual.
"""

from __future__ import annotations

import cv2
import numpy as np


def calculate_noise_score(
    image: np.ndarray,
) -> float:
    """
    Estimate image noise.

    Parameters
    ----------
    image:
        Input BGR image.

    Returns
    -------
    float
        Estimated noise score.
        Lower is better.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    blur = cv2.GaussianBlur(
        gray,
        (3, 3),
        0,
    )

    residual = cv2.absdiff(
        gray,
        blur,
    )

    return float(np.var(residual))


def is_noise_acceptable(
    noise_score: float,
    threshold: float = 100.0,
) -> bool:
    """
    Determine whether the noise level is acceptable.

    Parameters
    ----------
    noise_score:
        Estimated noise score.

    threshold:
        Maximum acceptable noise.

    Returns
    -------
    bool
    """

    return noise_score <= threshold