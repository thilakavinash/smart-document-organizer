from dataclasses import dataclass, field


@dataclass(slots=True)
class OrganizationResult:

    folder: str = ""

    filename: str = ""

    destination: str = ""

    tags: list[str] = field(default_factory=list)

    moved: bool = False