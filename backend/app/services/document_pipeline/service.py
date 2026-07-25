"""
DOCUMENTIQ

Complete Document Pipeline
"""

from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.services.persistence.service import PersistenceService
from app.core.pipeline.context import PipelineContext

from app.services.ocr.service import OCRProcessingService
from app.services.layoutlmv3.service import LayoutLMv3Service
from app.services.document_intelligence.service import (
    DocumentIntelligenceService,
)
from app.services.gemini.service import GeminiService
from app.services.organizer.service import OrganizerService
from app.core.pipeline.models.enums import ProcessingStatus


class DocumentPipelineService:

    def __init__(self):

        self.ocr = OCRProcessingService()

        #self.layout = LayoutLMv3Service()

        self.intelligence = DocumentIntelligenceService()

        self.gemini = GeminiService()

        self.organizer = OrganizerService()

    def process(
        self,
        context: PipelineContext,
    ):

        print("===== DOCUMENT PIPELINE START =====")

        try:

           ocr = self.ocr.process(context)
           print("✓ OCR completed")

           if not ocr.success:
                context.state.status = ProcessingStatus.FAILED
                context.state.errors.append("OCR failed")
                return context

           self.intelligence.process(context)
           print("✓ Intelligence completed")
           
           self.gemini.process(context)
           print("✓ Gemini completed")
           
           self.organizer.process(context)
           print("✓ Organizer completed")
           
           context.state.status = ProcessingStatus.COMPLETED

        except Exception as ex:

           context.state.status = ProcessingStatus.FAILED
           context.state.errors.append(str(ex))
           print("PIPELINE ERROR:", ex)
 
        print("===== DOCUMENT PIPELINE END =====")

        return context
