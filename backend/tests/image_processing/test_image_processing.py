"""
DOCUMENTIQ

Module 1 Test Suite

Image Processing
"""

from pathlib import Path

import cv2
import numpy as np

from app.core.pipeline.context import PipelineContext
from app.services.image_processing.blur import calculate_blur_score
from app.services.image_processing.brightness import (
    calculate_brightness_score,
)
from app.services.image_processing.contrast import (
    calculate_contrast_score,
)
from app.services.image_processing.noise import (
    calculate_noise_score,
)
from app.services.image_processing.shadow import (
    calculate_shadow_score,
)
from app.services.image_processing.rotation import (
    auto_rotate,
)
from app.services.image_processing.deskew import (
    deskew_image,
)
from app.services.image_processing.perspective import (
    correct_perspective,
)
from app.services.image_processing.resize import (
    resize_for_ocr,
)
from app.services.image_processing.enhancement import (
    enhance_for_ocr,
)
from app.services.image_processing.service import (
    ImageProcessingService,
)


TEST_IMAGE = "tests/sample_bill.jpg"
def test_blur():

    image = cv2.imread(TEST_IMAGE)

    score = calculate_blur_score(image)

    assert score >= 0

def test_brightness():

    image = cv2.imread(TEST_IMAGE)

    score = calculate_brightness_score(image)

    assert score >= 0

def test_contrast():

    image = cv2.imread(TEST_IMAGE)

    score = calculate_contrast_score(image)

    assert score >= 0

def test_noise():

    image = cv2.imread(TEST_IMAGE)

    score = calculate_noise_score(image)

    assert score >= 0

def test_shadow():

    image = cv2.imread(TEST_IMAGE)

    score = calculate_shadow_score(image)

    assert score >= 0

def test_rotation():

    image = cv2.imread(TEST_IMAGE)

    rotated, angle = auto_rotate(image)

    assert rotated is not None

    assert isinstance(angle, float)

def test_deskew():

    image = cv2.imread(TEST_IMAGE)

    corrected, angle = deskew_image(image)

    assert corrected is not None

    assert isinstance(angle, float)

def test_perspective():

    image = cv2.imread(TEST_IMAGE)

    corrected = correct_perspective(image)

    assert corrected is not None

def test_resize():

    image = cv2.imread(TEST_IMAGE)

    resized = resize_for_ocr(image)

    assert resized is not None

def test_resize():

    image = cv2.imread(TEST_IMAGE)

    resized = resize_for_ocr(image)

    assert resized is not None

def test_enhancement():

    image = cv2.imread(TEST_IMAGE)

    enhanced = enhance_for_ocr(image)

    assert enhanced is not None

def test_image_processing_service():

    context = PipelineContext()

    context.document.filename = "sample_bill.jpg"

    context.document.file_path = TEST_IMAGE

    service = ImageProcessingService()

    response = service.process(context)

    assert response.success

    assert context.artifacts.image_quality is not None

    assert context.artifacts.enhanced_image is not None