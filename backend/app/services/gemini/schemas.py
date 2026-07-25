"""
DOCUMENTIQ

Gemini Response Schema
"""

from pydantic import BaseModel, Field


class DocumentField(BaseModel):
    key: str
    value: str


class GeminiSchema(BaseModel):

    document_type: str = Field(
        description="Predicted document type"
    )

    confidence: float = Field(
        ge=0,
        le=1,
    )

    fields: list[DocumentField] = Field(
        default_factory=list
    )

    summary: str

    folder: str

    tags: list[str] = Field(
        default_factory=list
    )

    validation_notes: list[str] = Field(
        default_factory=list
    )