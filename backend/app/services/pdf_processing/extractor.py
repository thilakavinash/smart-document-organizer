"""
DOCUMENTIQ

Native PDF Extraction

Primary Engine:
    PyMuPDF
"""

from __future__ import annotations
from .detector import NativeTextDetector
from time import perf_counter

import fitz

from app.core.pipeline.models.pdf import (
    PDFExtractionResult,
    PDFMetadata,
)

from app.core.logging.logger import get_logger

logger = get_logger(__name__)


class NativePDFExtractor:
    """
    Native PDF extractor using PyMuPDF.
    """

    ENGINE = "PyMuPDF"

    def extract(
        self,
        pdf_path: str,
    ) -> tuple[PDFMetadata, PDFExtractionResult]:

        logger.info(
            "Opening PDF: %s",
            pdf_path,
        )

        start = perf_counter()

        document = fitz.open(pdf_path)

        metadata = PDFMetadata()

        metadata.file_name = pdf_path.split("\\")[-1]

        metadata.page_count = len(document)

        metadata.is_encrypted = bool(document.needs_pass)

        pdf_info = document.metadata

        metadata.title = pdf_info.get("title")

        metadata.author = pdf_info.get("author")

        metadata.creator = pdf_info.get("creator")

        metadata.producer = pdf_info.get("producer")

        extracted_text = []

        pages_with_text = []

        for page_number in range(len(document)):

            page = document.load_page(page_number)

            text = page.get_text().strip()

            if text:

                extracted_text.append(text)

                pages_with_text.append(page_number + 1)

        final_text = "\n".join(extracted_text)

        metadata.has_native_text = len(final_text) > 0

        result = PDFExtractionResult()

        result.extraction_engine = self.ENGINE

        result.extracted_text = final_text

        result.pages_with_text = pages_with_text

        detector = NativeTextDetector()

        result.requires_ocr = detector.requires_ocr(
                    result
                   )
        
        metadata.has_native_text = (
                        not result.requires_ocr
                        )

        result.processing_time_ms = (
            perf_counter() - start
        ) * 1000

        logger.info(
            "PDF Extraction Complete (%d pages)",
            metadata.page_count,
        )

        document.close()

        return metadata, result