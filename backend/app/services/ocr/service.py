"""
DOCUMENTIQ

OCR Processing Service

Module 3:
OCR Pipeline
"""

from __future__ import annotations

from time import perf_counter

from app.core.logging.logger import get_logger
from app.core.pipeline.base_service import BaseService
from app.core.pipeline.context import PipelineContext
from app.core.pipeline.response import ModuleResponse
from app.core.pipeline.models.enums import (
    PipelineStage,
    ProcessingStatus,
    OCREngine,
)

from .config import (
    ENABLE_TESSERACT_FALLBACK,
    MIN_PAGE_CONFIDENCE,
)

from .preprocessing import OCRPreprocessor
from .language import OCRLanguageDetector
from .paddle_engine import PaddleOCREngine
from .tesseract_engine import TesseractOCREngine
from .postprocessing import OCRPostProcessor
from .confidence import OCRConfidenceEstimator

logger = get_logger(__name__)


class OCRProcessingService(BaseService):
    """
    Main OCR orchestration service.
    """

    def __init__(self):

        self.preprocessor = OCRPreprocessor()

        self.language_detector = OCRLanguageDetector()

        self.engine = PaddleOCREngine()

        self.tesseract = TesseractOCREngine()

        self.postprocessor = OCRPostProcessor()

        self.confidence = OCRConfidenceEstimator()

    def process(
        self,
        context: PipelineContext,
    ) -> ModuleResponse:

        logger.info("Starting OCR")

        start = perf_counter()

        context.state.current_stage = PipelineStage.OCR

        context.state.status = ProcessingStatus.RUNNING

        image = context.artifacts.enhanced_image

        if image is None:

            context.state.status = ProcessingStatus.FAILED

            return ModuleResponse(
                success=False,
                errors=["No image available for OCR"],
            )

        processed = image

        language = self.language_detector.detect()

        logger.info("Image size = %s", processed.shape)

        ocr_start = perf_counter()

        raw = self.engine.extract(
            processed,
            language=language,
        )
 
        ocr_time = perf_counter() - ocr_start

        logger.info("PaddleOCR took %.2f sec", ocr_time)

        height, width = processed.shape[:2]

        result = self.postprocessor.build_result(
            raw_result=raw,
            image_width=width,
            image_height=height,
            engine=OCREngine.PADDLEOCR,
        )

        result.language = language

        result.confidence = self.confidence.calculate(
            result
        )

        #
        # Optional Tesseract fallback
        #
        if (
            ENABLE_TESSERACT_FALLBACK
            and
            result.confidence < MIN_PAGE_CONFIDENCE
        ):

            try:

                self.tesseract.extract(
                    image,
                    language,
                )

            except Exception as ex:

                logger.warning(
                    "Tesseract unavailable: %s",
                    ex,
                )

        processing_time = (
            perf_counter() - start
        ) * 1000

        result.processing_time_ms = processing_time

        context.artifacts.ocr = result

        context.metrics.processing_time_ms = processing_time

        context.state.status = ProcessingStatus.SUCCESS

        logger.info(
            "OCR completed using %s",
            result.engine.value,
        )
        logger.info(
              "OCR finished. Confidence=%.2f Pages=%d",
               result.confidence,
               result.page_count,
            )
        
        return ModuleResponse(
            success=True,
            confidence=result.confidence,
            processing_time_ms=processing_time,
            engine=result.engine.value,
            output=result,
            metadata={
                "ocr_time_seconds": ocr_time,
                "image_size": list(processed.shape),
    },
)