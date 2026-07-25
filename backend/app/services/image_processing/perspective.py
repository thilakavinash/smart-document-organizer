"""
DOCUMENTIQ - Perspective Correction

Corrects perspective distortion in document images.
"""

from __future__ import annotations

import cv2
import numpy as np


def correct_perspective(
    image: np.ndarray,
) -> np.ndarray:
    """
    Attempt to correct perspective distortion.

    If no document contour is found,
    the original image is returned.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        0,
    )

    edged = cv2.Canny(
        blurred,
        75,
        200,
    )

    contours, _ = cv2.findContours(
        edged,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True,
    )[:5]

    for contour in contours:

        perimeter = cv2.arcLength(
            contour,
            True,
        )

        approx = cv2.approxPolyDP(
            contour,
            0.02 * perimeter,
            True,
        )

        if len(approx) == 4:

            pts = approx.reshape(4, 2).astype("float32")

            rect = order_points(pts)

            (tl, tr, br, bl) = rect

            width_a = np.linalg.norm(br - bl)
            width_b = np.linalg.norm(tr - tl)

            max_width = int(max(width_a, width_b))

            height_a = np.linalg.norm(tr - br)
            height_b = np.linalg.norm(tl - bl)

            max_height = int(max(height_a, height_b))

            destination = np.array(
                [
                    [0, 0],
                    [max_width - 1, 0],
                    [max_width - 1, max_height - 1],
                    [0, max_height - 1],
                ],
                dtype="float32",
            )

            matrix = cv2.getPerspectiveTransform(
                rect,
                destination,
            )

            return cv2.warpPerspective(
                image,
                matrix,
                (max_width, max_height),
            )

    return image


def order_points(
    points: np.ndarray,
) -> np.ndarray:
    """
    Order four corner points as:
    top-left,
    top-right,
    bottom-right,
    bottom-left.
    """

    rectangle = np.zeros(
        (4, 2),
        dtype="float32",
    )

    s = points.sum(axis=1)

    rectangle[0] = points[np.argmin(s)]

    rectangle[2] = points[np.argmax(s)]

    diff = np.diff(
        points,
        axis=1,
    )

    rectangle[1] = points[np.argmin(diff)]

    rectangle[3] = points[np.argmax(diff)]

    return rectangle