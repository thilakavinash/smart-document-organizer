"""
DOCUMENTIQ - Module Response

Defines the standard response contract used by every
processing module within the DOCUMENTIQ pipeline.

Every module returns a ModuleResponse.

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ModuleResponse:
    """
    Standard response returned by every processing module.

    This response is used for logging, orchestration,
    benchmarking and error handling.
    """

    # --------------------------------------------------
    # Execution Status
    # --------------------------------------------------

    success: bool = True

    # --------------------------------------------------
    # Confidence
    # --------------------------------------------------

    confidence: float = 0.0

    # --------------------------------------------------
    # Performance
    # --------------------------------------------------

    processing_time_ms: float = 0.0

    # --------------------------------------------------
    # Engine Information
    # --------------------------------------------------

    engine: str | None = None

    # --------------------------------------------------
    # Output
    # --------------------------------------------------

    output: Any = None

    # --------------------------------------------------
    # Metadata
    # --------------------------------------------------

    metadata: dict[str, Any] = field(default_factory=dict)

    # --------------------------------------------------
    # Diagnostics
    # --------------------------------------------------

    warnings: list[str] = field(default_factory=list)

    errors: list[str] = field(default_factory=list)