"""
DOCUMENTIQ Image Processing Configuration
"""

# ==========================================================
# Blur
# ==========================================================

BLUR_THRESHOLD = 100.0

BLUR_MIN = 100
BLUR_FAIR = 300
BLUR_GOOD = 600
BLUR_EXCELLENT = 1000

# ==========================================================
# Brightness    
# ==========================================================

BRIGHTNESS_MIN = 80.0
BRIGHTNESS_MAX = 200.0
BRIGHTNESS_IDEAL = 128.0

# ==========================================================
# Contrast
# ==========================================================

CONTRAST_THRESHOLD = 40.0

CONTRAST_FAIR = 30
CONTRAST_GOOD = 45
CONTRAST_EXCELLENT = 60

# ==========================================================
# Noise
# ==========================================================

NOISE_THRESHOLD = 100.0

NOISE_GOOD = 10
NOISE_FAIR = 30
NOISE_POOR = 60

# ==========================================================
# Shadow
# ==========================================================

SHADOW_THRESHOLD = 20.0

SHADOW_GOOD = 5
SHADOW_FAIR = 10
SHADOW_POOR = 20

# ==========================================================
# Resolution
# ==========================================================

TARGET_DPI = 300

OCR_MIN_WIDTH = 1500
OCR_MIN_HEIGHT = 2000

# ==========================================================
# Quality
# ==========================================================

QUALITY_WEIGHT_BLUR = 0.30
QUALITY_WEIGHT_BRIGHTNESS = 0.20
QUALITY_WEIGHT_CONTRAST = 0.15
QUALITY_WEIGHT_NOISE = 0.15
QUALITY_WEIGHT_SHADOW = 0.10
QUALITY_WEIGHT_RESOLUTION = 0.10