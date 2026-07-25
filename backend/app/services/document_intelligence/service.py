"""
DOCUMENTIQ

Document Intelligence Service
"""

from app.services.document_intelligence.models import (
    IntelligenceResult,
)


class DocumentIntelligenceService:

    def process(
        self,
        context,
    ):

        ocr = context.artifacts.ocr

        result = IntelligenceResult(

            cleaned_text=ocr.full_text,

            key_values={},

            headers=[],

            footers=[],

            tables=[],

            statistics={
                "pages": ocr.page_count,
                "confidence": ocr.confidence,
            },

        )

        context.artifacts.intelligence = result

        return result