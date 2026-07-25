import cv2

from app.services.layoutlmv3.layout_engine import LayoutLMv3Engine
from app.services.layoutlmv3.processor import LayoutProcessor
from app.services.ocr.postprocessing import OCRPostProcessor
from app.core.pipeline.models.enums import OCREngine

# Replace this with your OCR result from the pipeline
raw_result = ...

image = cv2.imread(
    r"C:\Users\a\Downloads\organized_documents (7)\Electricity_Bill\Electricity_Bill_DharamVeerPuri_Jun2025.jpg"
)

processor = LayoutProcessor()

ocr = OCRPostProcessor().build_result(
    raw_result=raw_result,
    image_width=image.shape[1],
    image_height=image.shape[0],
    engine=OCREngine.PADDLEOCR,  # Use your actual enum name
)

words, boxes = processor.prepare(ocr)

engine = LayoutLMv3Engine()

embedding = engine.encode(
    image=image,
    words=words,
    boxes=boxes,
)

print(embedding.shape)