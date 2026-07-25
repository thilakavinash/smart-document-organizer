"""
DOCUMENTIQ

Master AI Pipeline
"""

from app.core.pipeline.context import PipelineContext

from app.services.image_processing.service import ImageProcessingService
from app.services.pdf_processing.service import PDFProcessingService
from app.services.ocr.service import OCRProcessingService
from app.services.layoutlmv3.service import LayoutLMv3Service
from app.services.document_intelligence.service import (
    DocumentIntelligenceService,
)
from app.services.gemini.service import GeminiService
from app.services.organizer.service import OrganizerService


class DocumentPipelineService:

    def __init__(self):

        self.image = ImageProcessingService()

        self.pdf = PDFProcessingService()

        self.ocr = OCRProcessingService()

        self.layout = LayoutLMv3Service()

        self.intelligence = DocumentIntelligenceService()

        self.gemini = GeminiService()

        self.organizer = OrganizerService()

    def process(
        self,
        context: PipelineContext,
    ):

        #
        # Image Enhancement
        #

        self.image.process(context)

        #
        # PDF
        #

        self.pdf.process(context)

        #
        # OCR
        #

        self.ocr.process(context)

        #
        # LayoutLMv3
        #

        layout_embedding = self.layout.process(

            context.artifacts.enhanced_image,

            context.artifacts.ocr,

        )

        context.artifacts.layout_embedding = layout_embedding

        #
        # Document Intelligence
        #

        self.intelligence.process(context)

        #
        # Gemini
        #

        self.gemini.process(context)

        #
        # Organizer
        #

        organization = self.organizer.process(context)

        context.artifacts.organization = organization

        return context