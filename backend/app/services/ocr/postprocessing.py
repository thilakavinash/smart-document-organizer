"""
DOCUMENTIQ

OCR Post Processing
"""

from __future__ import annotations

from uuid import uuid4

from app.core.pipeline.models.enums import OCREngine
from app.core.pipeline.models.ocr import (
    BoundingBox,
    OCRLine,
    OCRPage,
    OCRResult,
    OCRWord,
)


class OCRPostProcessor:
    """
    Converts PaddleOCR output into OCRResult.
    """

    def build_result(
        self,
        raw_result,
        image_width: int,
        image_height: int,
        engine: OCREngine,
    ) -> OCRResult:

        page = OCRPage(
            page_number=1,
            page_id=str(uuid4()),
            width=image_width,
            height=image_height,
        )

        full_text = []

        confidences = []

        #
        # PaddleOCR returns:
        #
        # [
        #   [
        #       [
        #           [[x1,y1],[x2,y2],[x3,y3],[x4,y4]],
        #           ("text", confidence)
        #       ],
        #       ...
        #   ]
        # ]
        #
        if raw_result is None:
            return OCRResult(
                full_text="",
                lines=[],
                words=[],
                confidence=0.0
            )

        if not raw_result:
                return OCRResult(
                    full_text="",
                    lines=[],
                    words=[],
                    confidence=0.0
                )

        if raw_result[0] is None:
            return OCRResult(
                full_text="",
                lines=[],
                words=[],
                confidence=0.0
            )

        for line_data in raw_result[0]:

            box = line_data[0]

            text = line_data[1][0]

            confidence = float(line_data[1][1])

            bbox = BoundingBox(
                x_min=float(box[0][0]),
                y_min=float(box[0][1]),
                x_max=float(box[2][0]),
                y_max=float(box[2][1]),
            )

            word = OCRWord(
                word_id=str(uuid4()),
                text=text,
                confidence=confidence,
                bounding_box=bbox,
            )

            line = OCRLine(
                line_id=str(uuid4()),
                words=[word],
                confidence=confidence,
            )

            page.lines.append(line)

            full_text.append(text)

            confidences.append(confidence)

        average = (
            sum(confidences) / max(len(confidences), 1)
        )

        return OCRResult(
            engine=engine,
            pages=[page],
            page_count=1,
            full_text="\n".join(full_text),
            confidence=average,
        )