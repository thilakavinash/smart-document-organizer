"""
DOCUMENTIQ

Module 3 Test Suite

OCR Pipeline
"""

import cv2

from app.core.pipeline.context import PipelineContext

from app.services.ocr.preprocessing import OCRPreprocessor
from app.services.ocr.language import OCRLanguageDetector
from app.services.ocr.easyocr_engine import EasyOCREngine
from app.services.ocr.postprocessing import OCRPostProcessor
from app.services.ocr.confidence import OCRConfidenceEstimator
from app.services.ocr.service import OCRProcessingService
from app.core.pipeline.models.enums import OCREngine


TEST_IMAGE = "tests/sample_bill.jpg"


def test_ocr_pipeline():

    image = cv2.imread(TEST_IMAGE)

    assert image is not None

    # ------------------------------------
    # Preprocessing
    # ------------------------------------

    preprocessor = OCRPreprocessor()

    processed = preprocessor.preprocess(image)

    assert processed is not None

    # ------------------------------------
    # PaddleOCR
    # ------------------------------------

    ocr = EasyOCREngine()

    raw = ocr.extract(
    processed,
    language=["en"],
   ) 

    assert raw is not None

    # ------------------------------------
    # Post Processing
    # ------------------------------------

    postprocessor = OCRPostProcessor()

    h, w = processed.shape[:2]

    result = postprocessor.build_result(
        raw_result=raw,
        image_width=w,
        image_height=h,
        engine=OCREngine.EASYOCR,
    )

    assert result.pages

    assert result.full_text != ""

    # ------------------------------------
    # Confidence
    # ------------------------------------

    estimator = OCRConfidenceEstimator()

    confidence = estimator.calculate(result)

    assert confidence >= 0.0

    # ------------------------------------
    # Language
    # ------------------------------------

    detector = OCRLanguageDetector()

    language = detector.detect(result)

    assert language == "en"

    # ------------------------------------
    # Service
    # ------------------------------------

    context = PipelineContext()

    context.document.filename = "sample_bill.jpg"

    context.document.file_path = TEST_IMAGE

    context.artifacts.enhanced_image = image

    service = OCRProcessingService()

    response = service.process(context)

    assert response.success

    assert context.artifacts.ocr is not None

    assert context.artifacts.ocr.full_text != ""