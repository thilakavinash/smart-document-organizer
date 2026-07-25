"""
DOCUMENTIQ

OCR Configuration

Central configuration for OCR engines.
"""

# ==========================================================
# PaddleOCR
# ==========================================================

SUPPORTED_LANGUAGES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "pa": "Punjabi",
}

PADDLE_USE_GPU = False

PADDLE_USE_ANGLE_CLASSIFIER = True

PADDLE_DETECTION_THRESHOLD = 0.3

PADDLE_BOX_THRESHOLD = 0.5

# ==========================================================
# Tesseract
# ==========================================================

TESSERACT_LANGUAGE = "eng"

TESSERACT_PSM = 6

TESSERACT_OEM = 3

# ==========================================================
# OCR Quality
# ==========================================================

MIN_WORD_CONFIDENCE = 0.50

MIN_LINE_CONFIDENCE = 0.60

MIN_PAGE_CONFIDENCE = 0.70

# ==========================================================
# Image
# ==========================================================

OCR_TARGET_DPI = 300

MAX_IMAGE_SIZE = 3500

# ==========================================================
# Pipeline
# ==========================================================

ENABLE_TESSERACT_FALLBACK = False

ENABLE_LANGUAGE_DETECTION = True