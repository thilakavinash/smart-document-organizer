"""
Permanent regression tests for the DOCUMENTIQ Core Framework.

These tests ensure that future changes do not break the
shared pipeline architecture.
"""

from app.core.pipeline.context import (
    PipelineContext,
    DocumentInfo,
    PipelineState,
    PipelineArtifacts,
    PipelineMetrics,
)

from app.core.pipeline.models.image import ImageQuality

from app.core.pipeline.models.ocr import (
    BoundingBox,
    OCRWord,
    OCRLine,
    OCRPage,
    OCRResult,
)

from app.core.pipeline.models.metadata import DocumentMetadata

from app.core.pipeline.models.classification import (
    ClassificationResult,
    EntityExtractionResult,
)

from app.core.pipeline.models.validation import ValidationResult

from app.core.pipeline.models.enums import (
    ProcessingStatus,
    PipelineStage,
    OCREngine,
    AIModel,
    DocumentCategory,
    DocumentType,
)


def test_pipeline_context_creation():
    context = PipelineContext()

    assert isinstance(context.document, DocumentInfo)
    assert isinstance(context.state, PipelineState)
    assert isinstance(context.artifacts, PipelineArtifacts)
    assert isinstance(context.metrics, PipelineMetrics)


def test_processing_status():
    assert ProcessingStatus.PENDING.value == "pending"


def test_pipeline_stage():
    assert PipelineStage.UPLOAD.value == "upload"


def test_image_quality():
    quality = ImageQuality()

    assert quality.quality_score == 0.0
    assert quality.dpi == 300


def test_bounding_box():

    box = BoundingBox(
        0,
        0,
        100,
        200,
    )

    assert box.width == 100
    assert box.height == 200
    assert box.area == 20000


def test_ocr_models():

    word = OCRWord(
        word_id="1",
        text="Hello",
        confidence=0.98,
        bounding_box=BoundingBox(
            0,
            0,
            10,
            10,
        ),
    )

    line = OCRLine(
        line_id="line1",
        words=[word],
    )

    page = OCRPage(
        page_number=1,
        page_id="page1",
        width=1000,
        height=1500,
        lines=[line],
    )

    result = OCRResult(
        engine=OCREngine.PADDLEOCR,
        pages=[page],
    )

    assert result.engine == OCREngine.PADDLEOCR
    assert len(result.pages) == 1


def test_metadata():
    metadata = DocumentMetadata()

    assert metadata.page_count == 1


def test_classification():
    classification = ClassificationResult(
        model=AIModel.LAYOUTLMV3,
        document_category=DocumentCategory.UTILITY,
        document_type=DocumentType.ELECTRICITY_BILL,
    )

    assert classification.model == AIModel.LAYOUTLMV3


def test_entity_extraction():
    entities = EntityExtractionResult()

    assert entities.entities == []


def test_validation():
    validation = ValidationResult()

    assert validation.is_valid is False