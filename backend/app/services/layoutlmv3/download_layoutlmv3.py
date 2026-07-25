from transformers import AutoProcessor
from transformers import LayoutLMv3ForTokenClassification

MODEL = "microsoft/layoutlmv3-base"

print("Downloading Processor...")

AutoProcessor.from_pretrained(MODEL)

print("Downloading Model...")

LayoutLMv3ForTokenClassification.from_pretrained(MODEL)

print("Done")