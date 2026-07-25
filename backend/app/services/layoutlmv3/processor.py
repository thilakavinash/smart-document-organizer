"""
DOCUMENTIQ

Layout Processor
"""

from __future__ import annotations

from app.core.pipeline.models.ocr import (
    NormalizedBoundingBox,
)


class LayoutProcessor:

    def prepare(
        self,
        ocr_result,
    ):

        words = []

        boxes = []

        page = ocr_result.pages[0]

        width = page.width

        height = page.height

        for line in page.lines:

            for word in line.words:

                b = word.bounding_box

                normalized = NormalizedBoundingBox(
                    x_min=int(1000 * b.x_min / width),
                    y_min=int(1000 * b.y_min / height),
                    x_max=int(1000 * b.x_max / width),
                    y_max=int(1000 * b.y_max / height),
                )

                word.normalized_bounding_box = normalized

                words.append(word.text)

                boxes.append([
                    normalized.x_min,
                    normalized.y_min,
                    normalized.x_max,
                    normalized.y_max,
                ])

        return words, boxes