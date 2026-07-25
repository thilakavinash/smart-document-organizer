"""
DOCUMENTIQ - Image Processing API

Standalone API for testing the Image Processing module.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, UploadFile, File
import shutil
from pathlib import Path

from app.core.pipeline.context import PipelineContext
from app.services.image_processing.service import ImageProcessingService

router = APIRouter(
    prefix="/image-processing",
    tags=["Image Processing"],
)

UPLOAD_DIR = Path("temp_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/analyze")
async def analyze_image(
    file: UploadFile = File(...),
):
    """
    Analyze image quality.
    """

    file_path = UPLOAD_DIR / file.filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    context = PipelineContext()

    context.document.filename = file.filename
    context.document.file_path = str(file_path)

    service = ImageProcessingService()

    response = service.process(context)

    if not response.success:
        raise HTTPException(
            status_code=400,
            detail=response.errors,
        )

    return {
        "quality": context.artifacts.image_quality,
        "processing_time_ms": response.processing_time_ms,
    }