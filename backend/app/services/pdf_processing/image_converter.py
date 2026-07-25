"""
DOCUMENTIQ

PDF Image Converter

Converts PDF pages into OpenCV images for OCR.
"""

from __future__ import annotations

import fitz
import cv2
import numpy as np

from .config import PDF_RENDER_DPI


class PDFImageConverter:
    """
    Converts PDF pages to images.
    """

    def convert(
        self,
        pdf_path: str,
    ) -> list[np.ndarray]:

        document = fitz.open(pdf_path)

        images: list[np.ndarray] = []

        zoom = PDF_RENDER_DPI / 72

        matrix = fitz.Matrix(
            zoom,
            zoom,
        )

        for page in document:

            pix = page.get_pixmap(
                matrix=matrix,
                alpha=False,
            )

            image = np.frombuffer(
                pix.samples,
                dtype=np.uint8,
            )

            image = image.reshape(
                pix.height,
                pix.width,
                pix.n,
            )

            image = cv2.cvtColor(
                image,
                cv2.COLOR_RGB2BGR,
            )

            images.append(image)

        document.close()

        return images