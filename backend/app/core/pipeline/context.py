"""
DOCUMENTIQ - Pipeline Context

Defines the shared context object that flows through every stage
of the DOCUMENTIQ processing pipeline.

Pipeline:

Upload
    ↓
Image Processing
    ↓
PDF Extraction
    ↓
OCR
    ↓
Metadata Detection
    ↓
LayoutLM
    ↓
Validation
    ↓
Gemini
    ↓
Database

Every module receives a PipelineContext and returns the same
PipelineContext after enriching it.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.core.pipeline.models.enums import (
    ProcessingStatus,
    PipelineStage,
)
from app.core.pipeline.models.pdf import (
    PDFExtractionResult,
)
from app.core.pipeline.models.image import ImageQuality
from app.core.pipeline.models.ocr import OCRResult
from app.core.pipeline.models.metadata import DocumentMetadata
from app.core.pipeline.models.classification import (
    ClassificationResult,
    EntityExtractionResult,
)
from app.core.pipeline.models.validation import ValidationResult
from app.core.pipeline.models.pdf import (
    PDFMetadata,
)
from app.services.layoutlmv3.models import LayoutResult
from app.services.document_intelligence.models import IntelligenceResult
from app.services.gemini.models import GeminiResult
from app.services.organizer.models import OrganizationResult


# ==========================================================
# Document Information
# ==========================================================

@dataclass(slots=True)
class DocumentInfo:
    """
    Immutable information about the uploaded document.
    """

    document_id: str = field(default_factory=lambda: str(uuid4()))

    filename: str = ""

    file_path: str = ""

    mime_type: str = ""

    file_hash: str = ""

    page_count: int = 1


# ==========================================================
# Pipeline State
# ==========================================================

@dataclass(slots=True)
class PipelineState:
    """
    Current execution state of the pipeline.
    """

    status: ProcessingStatus = ProcessingStatus.PENDING

    current_stage: PipelineStage = PipelineStage.UPLOAD

    warnings: list[str] = field(default_factory=list)

    errors: list[str] = field(default_factory=list)


# ==========================================================
# Pipeline Artifacts
# ==========================================================

@dataclass(slots=True)
class PipelineArtifacts:
    """
    Processing outputs produced by individual modules.
    """

    image_quality: ImageQuality | None = None

    enhanced_image: object | None = None

    pdf_result: PDFExtractionResult | None = None

    pdf_images: list | None = None

    pdf_metadata: PDFMetadata | None = None

    native_text: str | None = None

    ocr: OCRResult | None = None

    layout: LayoutResult | None = None

    intelligence: IntelligenceResult | None = None

    gemini: GeminiResult | None = None

    organization: OrganizationResult | None = None

    metadata: DocumentMetadata | None = None

    classification: ClassificationResult | None = None

    entity_extraction: EntityExtractionResult | None = None

    validation: ValidationResult | None = None


# ==========================================================
# Pipeline Metrics
# ==========================================================

@dataclass(slots=True)
class PipelineMetrics:
    """
    Pipeline execution metrics.
    """

    started_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    finished_at: datetime | None = None

    processing_time_ms: float = 0.0


# ==========================================================
# Pipeline Context
# ==========================================================

@dataclass(slots=True)
class PipelineContext:
    """
    Shared context flowing through the DOCUMENTIQ pipeline.

    Every processing module receives this object,
    enriches it, and returns it.
    """

    document: DocumentInfo = field(default_factory=DocumentInfo)

    state: PipelineState = field(default_factory=PipelineState)

    artifacts: PipelineArtifacts = field(default_factory=PipelineArtifacts)

    metrics: PipelineMetrics = field(default_factory=PipelineMetrics)