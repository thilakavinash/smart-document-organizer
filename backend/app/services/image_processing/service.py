"""
DOCUMENTIQ - Image Processing Service

Module 1:
Image Quality Assessment & Enhancement

This service orchestrates all image processing steps and produces
an ImageQuality artifact that is stored in the PipelineContext.
"""
from __future__ import annotations

import cv2
from time import perf_counter
from app.core.pipeline.base_service import BaseService
from app.core.pipeline.context import PipelineContext
from app.core.pipeline.response import ModuleResponse
from app.core.pipeline.models.enums import (
    PipelineStage,
    ProcessingStatus,
)

from app.core.pipeline.models.image import ImageQuality

from app.core.logging.logger import get_logger

from .blur import calculate_blur_score
from .brightness import (
    calculate_brightness_score,
    is_brightness_good,
)
from .contrast import (
    calculate_contrast_score,
    is_contrast_good,
)
from .noise import (
    calculate_noise_score,
    is_noise_acceptable,
)
from .shadow import (
    calculate_shadow_score,
    has_shadow,
)
from .rotation import auto_rotate
from .deskew import deskew_image
from .perspective import correct_perspective
from .resize import resize_for_ocr
from .enhancement import enhance_for_ocr
from .quality import calculate_quality_score
from .config import (
    BLUR_THRESHOLD,
    NOISE_THRESHOLD,
    SHADOW_THRESHOLD,
    OCR_MIN_WIDTH,
)

logger = get_logger(__name__)


class ImageProcessingService(BaseService):
    """
    Main image preprocessing service.

    Responsibilities
    ----------------
    - Load image
    - Perform image quality assessment
    - Apply enhancements (future)
    - Populate PipelineContext
    """

    def process(
        self,
        context: PipelineContext,
    ) -> ModuleResponse:

        logger.info(
            "Starting image processing for %s",
            context.document.filename,
        )
        start_time = perf_counter()
        context.state.status = ProcessingStatus.RUNNING
        context.state.current_stage = PipelineStage.IMAGE_PROCESSING

        image = cv2.imread(context.document.file_path)

        if image is None:

            context.state.status = ProcessingStatus.FAILED

            return ModuleResponse(
                success=False,
                errors=[
                    f"Unable to read image: {context.document.file_path}"
                ],
            )

        height, width = image.shape[:2]

        blur = calculate_blur_score(image)

        brightness = calculate_brightness_score(image)

        contrast = calculate_contrast_score(image)

        noise = calculate_noise_score(image)

        shadow = calculate_shadow_score(image)

        image, rotation_angle = auto_rotate(image)

        image, skew_angle = deskew_image(image)

        image = correct_perspective(image)

        image = resize_for_ocr(
            image,
            OCR_MIN_WIDTH,
            )
        image = enhance_for_ocr(image)
        height, width = image.shape[:2]


        quality = ImageQuality(
                quality_score=0.0,

    blur_score=blur,
    brightness_score=brightness,
    contrast_score=contrast,
    noise_score=noise,
    shadow_score=shadow,
    rotation_angle=rotation_angle,
    skew_angle=skew_angle,

    width=width,
    height=height,

    is_blurry=blur < BLUR_THRESHOLD,
    is_brightness_good=is_brightness_good(brightness),
    is_contrast_good=is_contrast_good(contrast),
    is_noise_acceptable=is_noise_acceptable(
        noise,
        NOISE_THRESHOLD,
    ),
    has_shadow=has_shadow(
    shadow,
    SHADOW_THRESHOLD,
    ),
)
        quality.quality_score = calculate_quality_score(
                quality
                )
        context.artifacts.enhanced_image = image
        
        context.artifacts.image_quality = quality

        processing_time = (perf_counter() - start_time) * 1000
        
        context.metrics.processing_time_ms = processing_time
        context.state.status = ProcessingStatus.SUCCESS
        logger.info(
               "Image processing completed for %s",
                context.document.filename,
                )


        return ModuleResponse(
            success=True,
            confidence=1.0,
            processing_time_ms=processing_time,
            engine="OpenCV",
            output=quality,
)