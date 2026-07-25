"""
DOCUMENTIQ

Gemini Parser
"""

from .models import GeminiResult
from .schemas import GeminiSchema


class GeminiParser:

    def parse(
        self,
        result: GeminiSchema,
    ) -> GeminiResult:
        
        fields = {
                item.key: item.value
                for item in result.fields
            } 

        return GeminiResult(

            document_type=result.document_type,

            confidence=result.confidence,

            fields=fields,

            summary=result.summary,

            folder=result.folder,

            tags=result.tags,

            validation_notes=result.validation_notes,

        )