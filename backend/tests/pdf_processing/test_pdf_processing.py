"""
DOCUMENTIQ

Module 2 Test Suite

Native PDF Extraction
"""

import cv2

from app.core.pipeline.context import PipelineContext

from app.services.pdf_processing.extractor import (
    NativePDFExtractor,
)

from app.services.pdf_processing.detector import (
    NativeTextDetector,
)

from app.services.pdf_processing.fallback import (
    PDFPlumberExtractor,
)

from app.services.pdf_processing.image_converter import (
    PDFImageConverter,
)

from app.services.pdf_processing.service import (
    PDFProcessingService,
)


TEST_PDF = "tests/sample.pdf"


def test_module2_complete():

    context = PipelineContext()

    context.document.filename = "sample.pdf"

    context.document.file_path = TEST_PDF

    service = PDFProcessingService()

    response = service.process(context)

    assert response.success

    assert context.artifacts.pdf_metadata is not None

    assert context.artifacts.pdf_result is not None


def test_pymupdf():

    extractor = NativePDFExtractor()

    metadata, result = extractor.extract(TEST_PDF)

    assert metadata.page_count > 0

    assert result.extraction_engine == "PyMuPDF"


def test_detector():

    extractor = NativePDFExtractor()

    _, result = extractor.extract(TEST_PDF)

    detector = NativeTextDetector()

    assert detector.requires_ocr(result) is False


def test_pdfplumber():

    extractor = PDFPlumberExtractor()

    result = extractor.extract(TEST_PDF)

    assert result.extraction_engine == "pdfplumber"


def test_pdf_to_images():

    converter = PDFImageConverter()

    images = converter.convert(TEST_PDF)

    assert len(images) > 0

    assert images[0] is not None

    assert len(images) > 0
    assert images[0].shape[0] > 0
    assert images[0].shape[1] > 0