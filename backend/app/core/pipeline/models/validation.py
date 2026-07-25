"""
DOCUMENTIQ - Core Pipeline Models

Validation Models

Shared dataclasses representing validation results produced
by the Validation & Normalization module.

Produced By:
    Validation Module

Consumed By:
    Database Layer
    Analytics
    Frontend Dashboard

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass, field

from app.core.pipeline.models.processing import ProcessingArtifact


# ---------------------------------------------------------
# Field Validation Result
# ---------------------------------------------------------

@dataclass(slots=True)
class FieldValidationResult:
    """
    Validation result for a single extracted field.
    """

    field_name: str

    is_valid: bool

    confidence: float

    normalized_value: str | None = None

    message: str | None = None


# ---------------------------------------------------------
# Validation Result
# ---------------------------------------------------------

@dataclass(slots=True)
class ValidationResult(ProcessingArtifact):
    """
    Overall validation output.

    Produced after entity extraction and business-rule validation.
    """

    is_valid: bool = False

    confidence: float = 0.0

    validated_fields: list[FieldValidationResult] = field(
        default_factory=list
    )

    warnings: list[str] = field(default_factory=list)

    errors: list[str] = field(default_factory=list)