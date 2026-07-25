"""
DOCUMENTIQ

LayoutLMv3 Models
"""

from dataclasses import dataclass, field

import torch


@dataclass(slots=True)
class LayoutResult:
    """
    Output of LayoutLMv3.
    """

    embedding: torch.Tensor | None = None

    words: list[str] = field(default_factory=list)

    boxes: list[list[int]] = field(default_factory=list)

    confidence: float = 1.0