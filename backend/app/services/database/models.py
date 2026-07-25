from dataclasses import dataclass, field


@dataclass(slots=True)
class DocumentRecord:

    document_id: str

    filename: str

    document_type: str

    folder: str

    summary: str

    tags: list[str] = field(default_factory=list)

    fields: dict = field(default_factory=dict)

    embedding_path: str | None = None

    created_at: str = ""