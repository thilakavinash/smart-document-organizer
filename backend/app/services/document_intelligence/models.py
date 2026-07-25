from dataclasses import dataclass, field


@dataclass(slots=True)
class IntelligenceResult:

    cleaned_text: str = ""

    key_values: dict = field(default_factory=dict)

    tables: list = field(default_factory=list)

    headers: list[str] = field(default_factory=list)

    footers: list[str] = field(default_factory=list)

    statistics: dict = field(default_factory=dict)