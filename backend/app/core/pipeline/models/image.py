"""
DOCUMENTIQ - Core Pipeline Models

Image Quality Assessment Models

This module contains strongly typed dataclasses used throughout the
DOCUMENTIQ processing pipeline to represent the quality assessment
of uploaded document images.

Produced By:
    Image Processing Module

Consumed By:
    OCR Module
    Analytics Module
    Validation Module

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class ImageQuality:
    """
    Represents the quality assessment of an uploaded document image.

    This model is produced immediately after the Image Quality
    Assessment module and is passed through the PipelineContext
    to downstream modules.

    Attributes
    ----------
    quality_score:
        Overall image quality score (0-100).

    blur_score:
        Blur metric computed using Laplacian variance.

    brightness_score:
        Average brightness score.

    contrast_score:
        Contrast metric.

    noise_score:
        Estimated image noise level.

    shadow_score:
        Shadow severity score.

    width:
        Image width in pixels.

    height:
        Image height in pixels.

    dpi:
        Effective image DPI after normalization.

    rotation_angle:
        Rotation angle detected.

    skew_angle:
        Estimated skew angle.

    is_blurry:
        Indicates whether the image is considered blurry.

    is_low_resolution:
        Indicates whether image resolution is below threshold.

    has_shadow:
        Indicates presence of document shadows.

    warnings:
        Non-fatal warnings generated during assessment.

    enhancements_applied:
        Image enhancement operations performed.
    """

    # -------------------------------
    # Overall Quality
    # -------------------------------

    quality_score: float = 0.0

   # -------------------------------
# Raw Image Metrics
# -------------------------------

    blur_score: float = 0.0
    brightness_score: float = 0.0
    contrast_score: float = 0.0
    noise_score: float = 0.0
    shadow_score: float = 0.0

# -------------------------------
# Normalized Quality Metrics (0-100)
# -------------------------------

    blur_quality: float = 0.0
    brightness_quality: float = 0.0
    contrast_quality: float = 0.0
    noise_quality: float = 0.0
    shadow_quality: float = 0.0
    resolution_quality: float = 0.0


# Normalized metrics (0-100)

    blur_quality: float = 0.0
    brightness_quality: float = 0.0
    contrast_quality: float = 0.0
    noise_quality: float = 0.0
    shadow_quality: float = 0.0
    resolution_quality: float = 0.0

    # -------------------------------
    # Image Properties
    # -------------------------------

    width: int = 0
    height: int = 0
    dpi: int = 300

    rotation_angle: float = 0.0
    skew_angle: float = 0.0

    # -------------------------------
    # Flags
    # -------------------------------

    is_blurry: bool = False
    is_low_resolution: bool = False
    has_shadow: bool = False
    is_brightness_good: bool = True
    is_contrast_good: bool = True
    is_noise_acceptable: bool = True

    # -------------------------------
    # Processing Information
    # -------------------------------

    warnings: list[str] = field(default_factory=list)

    enhancements_applied: list[str] = field(default_factory=list)