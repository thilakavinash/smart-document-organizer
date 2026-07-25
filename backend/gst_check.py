import sys
sys.path.insert(0, '.')
from app.ai_engine.classification.classifier import REGEX_PATTERNS, DOCUMENT_KEYWORDS

with open("gst_check.txt", "w", encoding="utf-8") as f:
    f.write("--- REGEX_PATTERNS ---\n")
    for k, v in REGEX_PATTERNS.items():
        f.write(f"{k}: {v}\n")
    f.write("\n--- GST_Document KEYWORDS ---\n")
    f.write(str(DOCUMENT_KEYWORDS.get("GST_Document")))
