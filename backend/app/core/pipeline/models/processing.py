"""
DOCUMENTIQ - Core Pipeline Models

Processing Models

Shared base models used by processing artifacts produced
throughout the DOCUMENTIQ pipeline.

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


@dataclass(slots=True)
class ProcessingArtifact:
    """
    Base class for artifacts produced by processing stages.

    This class intentionally contains only minimal metadata
    required for artifact identification and versioning.
    """

    artifact_id: str = field(default_factory=lambda: str(uuid4()))

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    version: str = "1.0"