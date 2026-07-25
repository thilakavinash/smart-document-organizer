from dataclasses import dataclass, field


@dataclass(slots=True)
class GeminiResult:

    document_type: str

    confidence: float

    fields: dict = field(default_factory=dict)

    summary: str = ""

    folder: str = ""

    tags: list[str] = field(default_factory=list)

    validation_notes: list[str] = field(default_factory=list)