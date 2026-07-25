"""
DOCUMENTIQ

OCR Processing API
"""

from fastapi import APIRouter, File, UploadFile
import tempfile
import cv2

from app.core.pipeline.context import PipelineContext
from app.services.document_pipeline.service import (
    DocumentPipelineService,
)

router = APIRouter()


@router.post("/ocr-processing/analyze")
async def analyze_ocr(
    file: UploadFile = File(...),
):

    suffix = "." + file.filename.split(".")[-1]

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:

        tmp.write(await file.read())

        temp_path = tmp.name

    image = cv2.imread(temp_path)

    context = PipelineContext()

    context.document.filename = file.filename

    context.document.file_path = temp_path

    context.artifacts.enhanced_image = image

    pipeline = DocumentPipelineService()

    context = pipeline.process(context)

    return {

      "ocr": {

        "engine": context.artifacts.ocr.engine.value,
        "page_count": context.artifacts.ocr.page_count,
        "confidence": context.artifacts.ocr.confidence,
        "language": context.artifacts.ocr.language,
        "text": context.artifacts.ocr.full_text,

      },

      "gemini": {

        "document_type": context.artifacts.gemini.document_type,
        "confidence": context.artifacts.gemini.confidence,
        "fields": context.artifacts.gemini.fields,
        "summary": context.artifacts.gemini.summary,
        "folder": context.artifacts.gemini.folder,
        "tags": context.artifacts.gemini.tags,

      }

}