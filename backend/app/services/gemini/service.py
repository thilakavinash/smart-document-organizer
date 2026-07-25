"""
DOCUMENTIQ

Gemini Service
"""

from app.core.pipeline.context import PipelineContext

from .client import GeminiClient
from .parser import GeminiParser
from .prompt_builder import PromptBuilder
from .schemas import GeminiSchema
from app.core.logging.logger import get_logger

logger = get_logger(__name__)

class GeminiService:

    def __init__(self):

        self.client = GeminiClient()

        self.prompt_builder = PromptBuilder()

        self.parser = GeminiParser()

    def process(
        self,
        context: PipelineContext,
    ):

        prompt = self.prompt_builder.build(
            context
        )

        logger.info(f"Processing file: {context.document.filename}")
        logger.info(f"OCR length: {len(context.artifacts.ocr.full_text):,} characters")
        logger.info(f"Prompt length: {len(prompt):,} characters")

        parsed_schema = self.client.generate(
            prompt=prompt,
            schema=GeminiSchema,
        )

        result = self.parser.parse(parsed_schema)
        logger.info("Gemini extraction completed")

        context.artifacts.gemini = result

        return result