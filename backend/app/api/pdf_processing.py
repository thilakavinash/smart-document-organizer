"""
DOCUMENTIQ - PDF Processing API

Module 2 API
"""

from __future__ import annotations

from fastapi import APIRouter, UploadFile, File, HTTPException
from tempfile import NamedTemporaryFile
import shutil
import os

from app.core.pipeline.context import PipelineContext
from app.services.pdf_processing.service import PDFProcessingService

router = APIRouter()


@router.post("/pdf-processing/analyze")
async def analyze_pdf(
    file: UploadFile = File(...),
):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    with NamedTemporaryFile(
        delete=False,
        suffix=".pdf",
    ) as temp:

        shutil.copyfileobj(
            file.file,
            temp,
        )

        temp_path = temp.name

    try:

        context = PipelineContext()

        context.document.filename = file.filename

        context.document.file_path = temp_path

        service = PDFProcessingService()

        response = service.process(
            context,
        )

        return {
            "metadata": context.artifacts.pdf_metadata,
            "result": response.output,
            "processing_time_ms": response.processing_time_ms,
        }

    finally:

        if os.path.exists(temp_path):

            os.remove(temp_path)