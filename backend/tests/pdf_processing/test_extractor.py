from app.services.pdf_processing.extractor import (
    NativePDFExtractor,
)
from app.services.pdf_processing.detector import (
    NativeTextDetector,
)
from app.services.pdf_processing.fallback import (
    PDFPlumberExtractor,
)
TEST_PDF = "tests/sample.pdf"


def test_native_pdf_extraction():

    extractor = NativePDFExtractor()

    metadata, result = extractor.extract(
        TEST_PDF
    )

    assert metadata.page_count > 0

    assert result.processing_time_ms > 0

    assert result.extraction_engine == "PyMuPDF"

def test_detector():

    extractor = NativePDFExtractor()

    _, result = extractor.extract(
        TEST_PDF
    )

    detector = NativeTextDetector()

    assert detector.requires_ocr(result) is False

def test_pdfplumber_extractor():

    extractor = PDFPlumberExtractor()

    result = extractor.extract(
        TEST_PDF
    )

    assert result.processing_time_ms > 0

    assert result.extraction_engine == "pdfplumber"