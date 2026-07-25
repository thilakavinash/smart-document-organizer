"""
DOCUMENTIQ

Fallback PDF Extraction

Uses pdfplumber when the primary extractor
cannot retrieve sufficient native text.
"""

from __future__ import annotations

from time import perf_counter

import pdfplumber

from app.core.logging.logger import get_logger
from app.core.pipeline.models.pdf import PDFExtractionResult

logger = get_logger(__name__)


class PDFPlumberExtractor:
    """
    Secondary PDF extractor.

    Uses pdfplumber as a fallback engine.
    """

    ENGINE = "pdfplumber"

    def extract(
        self,
        pdf_path: str,
    ) -> PDFExtractionResult:

        logger.info(
            "Running pdfplumber extraction: %s",
            pdf_path,
        )

        start = perf_counter()

        extracted_pages: list[str] = []

        pages_with_text: list[int] = []

        with pdfplumber.open(pdf_path) as pdf:

            for page_index, page in enumerate(pdf.pages):

                text = page.extract_text() or ""

                text = text.strip()

                if text:

                    extracted_pages.append(text)

                    pages_with_text.append(page_index + 1)

        result = PDFExtractionResult()

        result.extraction_engine = self.ENGINE

        result.extracted_text = "\n".join(
            extracted_pages
        )

        result.pages_with_text = pages_with_text

        result.processing_time_ms = (
            perf_counter() - start
        ) * 1000

        return result