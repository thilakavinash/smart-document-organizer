"""
DOCUMENTIQ Image Quality Scoring

OCR-calibrated quality scoring engine.
"""

from __future__ import annotations

from app.core.pipeline.models.image import ImageQuality

from .config import *


# ---------------------------------------------------------
# Blur
# ---------------------------------------------------------

def normalize_blur(score: float) -> float:

    if score >= BLUR_EXCELLENT:
        return 100

    if score >= BLUR_GOOD:
        return 95

    if score >= BLUR_FAIR:
        return 85

    if score >= BLUR_MIN:
        return 70

    if score >= 50:
        return 40

    return 10


# ---------------------------------------------------------
# Brightness
# ---------------------------------------------------------

def normalize_brightness(score: float) -> float:

    difference = abs(score - BRIGHTNESS_IDEAL)

    if difference <= 15:
        return 100

    if difference <= 30:
        return 95

    if difference <= 45:
        return 90

    if difference <= 60:
        return 80

    if difference <= 80:
        return 65

    return 40


# ---------------------------------------------------------
# Contrast
# ---------------------------------------------------------

def normalize_contrast(score: float) -> float:

    if score >= CONTRAST_EXCELLENT:
        return 100

    if score >= CONTRAST_GOOD:
        return 90

    if score >= CONTRAST_FAIR:
        return 75

    if score >= CONTRAST_THRESHOLD:
        return 60

    return 35


# ---------------------------------------------------------
# Noise
# ---------------------------------------------------------

def normalize_noise(score: float) -> float:

    if score <= NOISE_GOOD:
        return 100

    if score <= NOISE_FAIR:
        return 90

    if score <= NOISE_POOR:
        return 75

    if score <= NOISE_THRESHOLD:
        return 60

    return 35


# ---------------------------------------------------------
# Shadow
# ---------------------------------------------------------

def normalize_shadow(score: float) -> float:

    if score <= SHADOW_GOOD:
        return 100

    if score <= SHADOW_FAIR:
        return 90

    if score <= SHADOW_POOR:
        return 75

    return 50


# ---------------------------------------------------------
# Resolution
# ---------------------------------------------------------

def normalize_resolution(width: int, height: int) -> float:

    if width >= OCR_MIN_WIDTH and height >= OCR_MIN_HEIGHT:
        return 100

    if width >= 1200:
        return 85

    if width >= 900:
        return 70

    return 50


# ---------------------------------------------------------
# Overall
# ---------------------------------------------------------

def calculate_quality_score(
    quality: ImageQuality,
) -> float:

    quality.blur_quality = normalize_blur(
        quality.blur_score
    )

    quality.brightness_quality = normalize_brightness(
        quality.brightness_score
    )

    quality.contrast_quality = normalize_contrast(
        quality.contrast_score
    )

    quality.noise_quality = normalize_noise(
        quality.noise_score
    )

    quality.shadow_quality = normalize_shadow(
        quality.shadow_score
    )

    quality.resolution_quality = normalize_resolution(
        quality.width,
        quality.height,
    )

    score = (
    quality.blur_quality * QUALITY_WEIGHT_BLUR
    + quality.brightness_quality * QUALITY_WEIGHT_BRIGHTNESS
    + quality.contrast_quality * QUALITY_WEIGHT_CONTRAST
    + quality.noise_quality * QUALITY_WEIGHT_NOISE
    + quality.shadow_quality * QUALITY_WEIGHT_SHADOW
    + quality.resolution_quality * QUALITY_WEIGHT_RESOLUTION
)

    return round(score, 2)