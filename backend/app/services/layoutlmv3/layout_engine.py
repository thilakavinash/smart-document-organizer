"""
DOCUMENTIQ

LayoutLMv3 Engine
"""

from __future__ import annotations

import torch

from transformers import (
    AutoProcessor,
    LayoutLMv3Model,
)
from time import perf_counter
from .config import MODEL_NAME


class LayoutLMv3Engine:

    def __init__(self):

        start = perf_counter()

        print("Loading LayoutLMv3 model...")

        self.device = torch.device("cpu")
        self.processor = AutoProcessor.from_pretrained(
            MODEL_NAME,
            apply_ocr=False,
        )
        self.model = LayoutLMv3Model.from_pretrained(
            MODEL_NAME
        )
        self.model.to(self.device)
        self.model.eval()

        print(f"LayoutLMv3 loaded in {perf_counter() - start:.2f} sec")

    def encode(
        self,
        image,
        words,
        boxes,
    ):

        encoding = self.processor(
            images=image,
            text=words,
            boxes=boxes,
            truncation=True,
            padding="max_length",
            max_length=512,
            return_tensors="pt",
        )

        encoding = {
            k: v.to(self.device)
            for k, v in encoding.items()
        }

        with torch.no_grad():

            outputs = self.model(**encoding)

        return outputs.last_hidden_state