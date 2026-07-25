from app.services.gemini.service import GeminiService
from app.core.pipeline.context import PipelineContext
from app.core.pipeline.models.enums import OCREngine
from app.core.pipeline.models.ocr import OCRResult

context = PipelineContext()

context.artifacts.ocr = OCRResult(
    engine=OCREngine.PADDLEOCR,
    page_count=1,
    full_text="""
TATA POWER DELHI DISTRIBUTION LIMITED

Bill of Supply for Electricity

Name:
MR. DHARAM VEER

Bill No:
10810739226

Bill Date:
15/06/2026

Amount Payable:
13750.00
""",
    confidence=0.95,
)

result = GeminiService().process(context)

print(result)