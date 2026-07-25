"""
DOCUMENTIQ - Core Pipeline Models

OCR Models

Canonical OCR representation used throughout the DOCUMENTIQ
processing pipeline.

Every OCR engine must convert its native output into these
dataclasses before the AI pipeline continues.

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass, field
from typing import Optional

from app.core.pipeline.models.enums import OCREngine


# ---------------------------------------------------------
# Bounding Box
# ---------------------------------------------------------

from dataclasses import dataclass


@dataclass(slots=True)
class BoundingBox:
    """
    Represents a rectangular region in an image.

    Coordinates are expressed in image pixel space unless
    otherwise specified.
    """

    x_min: float
    y_min: float
    x_max: float
    y_max: float

    @property
    def width(self) -> float:
        """Bounding box width."""
        return self.x_max - self.x_min

    @property
    def height(self) -> float:
        """Bounding box height."""
        return self.y_max - self.y_min

    @property
    def area(self) -> float:
        """Bounding box area."""
        return self.width * self.height
# ---------------------------------------------------------
# Normalized Bounding Box
# ---------------------------------------------------------

@dataclass(slots=True)
class NormalizedBoundingBox:
    """
    Bounding box normalized to LayoutLM's coordinate system.

    LayoutLM/LayoutXLM expects coordinates scaled to the range
    0–1000.
    """

    x_min: int
    y_min: int
    x_max: int
    y_max: int

# ---------------------------------------------------------
# OCR Word
# ---------------------------------------------------------

@dataclass(slots=True)
class OCRWord:
    """
    Represents one OCR word.
    """

    word_id: str

    text: str

    confidence: float

    bounding_box: BoundingBox

    normalized_bounding_box: NormalizedBoundingBox | None = None

    token_ids: list[int] = field(default_factory=list)


# ---------------------------------------------------------
# OCR Line
# ---------------------------------------------------------

@dataclass(slots=True)
class OCRLine:
    """
    Logical line of OCR words.
    """

    line_id: str

    words: list[OCRWord] = field(default_factory=list)

    confidence: float = 0.0


# ---------------------------------------------------------
# OCR Page
# ---------------------------------------------------------

@dataclass(slots=True)
class OCRPage:
    """
    Represents one OCR page.
    """

    page_number: int

    page_id: str

    width: int

    height: int

    lines: list[OCRLine] = field(default_factory=list)


# ---------------------------------------------------------
# OCR Result
# ---------------------------------------------------------

@dataclass(slots=True)
class OCRResult:
    """
    Canonical OCR output.

    This is the only OCR representation consumed by
    downstream AI modules.
    """

    engine: OCREngine

    pages: list[OCRPage] = field(default_factory=list)

    page_count: int = 0

    full_text: str = ""

    language: Optional[str] = None

    confidence: float = 0.0

    processing_time_ms: float = 0.0