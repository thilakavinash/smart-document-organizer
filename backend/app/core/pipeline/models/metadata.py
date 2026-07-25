"""
DOCUMENTIQ - Core Pipeline Models

Document Metadata Models

Shared dataclasses representing document-level metadata
detected during preprocessing.

Author:
    DOCUMENTIQ Engineering Team
"""

from dataclasses import dataclass

from app.core.pipeline.models.processing import ProcessingArtifact


@dataclass(slots=True)
class DocumentMetadata(ProcessingArtifact):
    """
    Metadata describing the overall document.

    Produced by:
        Document Metadata Detection Module

    Consumed by:
        LayoutLM
        Validation
        Analytics
    """

    language: str = "unknown"

    script: str = "unknown"

    is_multilingual: bool = False

    page_count: int = 1

    orientation: str = "portrait"

    contains_table: bool = False

    contains_handwriting: bool = False

    contains_signature: bool = False

    contains_stamp: bool = False