"""
DOCUMENTIQ

LayoutLMv3 Service

Module 4:
Layout Understanding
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
)

from .layout_engine import LayoutLMv3Engine
from .processor import LayoutProcessor
from .models import LayoutResult

logger = get_logger(__name__)


class LayoutLMv3Service(BaseService):

    def __init__(self):

        self.engine = LayoutLMv3Engine()

        self.processor = LayoutProcessor()

    def process(
        self,
        context: PipelineContext,
    ) -> ModuleResponse:

        logger.info("Starting LayoutLMv3")

        start = perf_counter()

        context.state.current_stage = PipelineStage.LAYOUTLM

        context.state.status = ProcessingStatus.RUNNING

        image = context.artifacts.enhanced_image

        ocr_result = context.artifacts.ocr

        if image is None:

            return ModuleResponse(
                success=False,
                errors=["No enhanced image found"],
            )

        if ocr_result is None:

            return ModuleResponse(
                success=False,
                errors=["OCR result missing"],
            )

        words, boxes = self.processor.prepare(
            ocr_result
        )

        embedding = self.engine.encode(
            image=image,
            words=words,
            boxes=boxes,
        )

        result = LayoutResult(
            embedding=embedding,
            words=words,
            boxes=boxes,
            confidence=1.0,
        )

        context.artifacts.layout = result

        processing_time = (
            perf_counter() - start
        ) * 1000

        context.metrics.processing_time_ms += processing_time

        context.state.status = ProcessingStatus.SUCCESS

        logger.info(
            "LayoutLMv3 completed in %.2f ms",
            processing_time,
        )

        return ModuleResponse(
            success=True,
            confidence=1.0,
            processing_time_ms=processing_time,
            output=result,
        )