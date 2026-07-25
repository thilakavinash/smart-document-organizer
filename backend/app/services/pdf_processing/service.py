"""
DOCUMENTIQ - PDF Processing Service

Module 2:
Native PDF Extraction

Orchestrates:
- PyMuPDF
- Native Text Detector
- pdfplumber Fallback
- PDF Image Conversion
"""

from __future__ import annotations

from app.core.logging.logger import get_logger
from app.core.pipeline.base_service import BaseService
from app.core.pipeline.context import PipelineContext
from app.core.pipeline.response import ModuleResponse
from app.core.pipeline.models.enums import (
    PipelineStage,
    ProcessingStatus,
)

from .extractor import NativePDFExtractor
from .fallback import PDFPlumberExtractor
from .detector import NativeTextDetector
from .image_converter import PDFImageConverter

logger = get_logger(__name__)


class PDFProcessingService(BaseService):
    """
    Native PDF Processing Service.
    """

    def __init__(self) -> None:

        self.primary = NativePDFExtractor()

        self.fallback = PDFPlumberExtractor()

        self.detector = NativeTextDetector()

        self.converter = PDFImageConverter()

    def process(
        self,
        context: PipelineContext,
    ) -> ModuleResponse:

        logger.info(
            "Starting PDF Processing: %s",
            context.document.filename,
        )

        context.state.current_stage = (
            PipelineStage.PDF_PROCESSING
        )

        context.state.status = (
            ProcessingStatus.RUNNING
        )
        

        metadata, result = self.primary.extract(
            context.document.file_path
        )
        metadata.file_name = context.document.filename
        
        context.artifacts.pdf_metadata = metadata

        if self.detector.requires_ocr(result):

            logger.info(
                "Primary extraction insufficient. Running pdfplumber."
            )

            fallback_result = self.fallback.extract(
                context.document.file_path
            )

            if (
                self.detector.score_extraction(fallback_result)
                >
                self.detector.score_extraction(result)
                ):
                result = fallback_result
                logger.info(
                    "Using pdfplumber extraction."
                )

                

        result.requires_ocr = self.detector.requires_ocr(
            result
        )

        if result.requires_ocr:

            logger.info(
                "PDF requires OCR. Converting pages."
            )

            context.artifacts.pdf_images = (
                self.converter.convert(
                    context.document.file_path
                )
            )

        context.artifacts.pdf_result = result

        context.state.status = (
            ProcessingStatus.SUCCESS
        )
        result.confidence = self.detector.estimate_confidence(
       result
       )

        return ModuleResponse(

            success=True,

            confidence=result.confidence,

            processing_time_ms=result.processing_time_ms,

            engine=result.extraction_engine,

            output=result,
        )