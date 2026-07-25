"""
DOCUMENTIQ - Core Pipeline Models

Classification & Entity Extraction Models

Shared dataclasses representing AI model outputs.

Produced By:
    LayoutLMv3
    LayoutXLM
    Gemini Vision (fallback)

Consumed By:
    Validation Module
    Database Layer
    Analytics

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass, field
from typing import Any

from app.core.pipeline.models.enums import (
    AIModel,
    DocumentCategory,
    DocumentType,
)
from app.core.pipeline.models.processing import ProcessingArtifact
from app.core.pipeline.models.ocr import BoundingBox


# ---------------------------------------------------------
# Extracted Entity
# ---------------------------------------------------------

@dataclass(slots=True)
class ExtractedEntity:
    """
    Represents one extracted entity from the document.

    Examples
    --------
    Person Name

    Address

    Provider

    Bill Number

    Consumer Number

    Passport Number

    PAN Number

    Aadhaar Number

    Amount

    Due Date
    """

    entity_id: str

    entity_type: str

    value: str

    confidence: float

    bounding_boxes: list[BoundingBox] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------
# Entity Extraction Result
# ---------------------------------------------------------

@dataclass(slots=True)
class EntityExtractionResult(ProcessingArtifact):
    """
    Output of entity extraction.
    """

    entities: list[ExtractedEntity] = field(default_factory=list)

    confidence: float = 0.0


# ---------------------------------------------------------
# Classification Result
# ---------------------------------------------------------

@dataclass(slots=True)
class ClassificationResult(ProcessingArtifact):
    """
    Output of document classification.
    """

    model: AIModel = AIModel.NONE

    document_category: DocumentCategory = DocumentCategory.UNKNOWN

    document_type: DocumentType = DocumentType.UNKNOWN

    confidence: float = 0.0