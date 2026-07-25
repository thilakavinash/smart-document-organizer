import re
from app.ai_engine.ocr.ocr_service import extract_text
from app.ai_engine.classification.keywords import DOCUMENT_KEYWORDS

path = r"processed_documents\Unclassified\Unclassified_Apr2026.jpg"
result = extract_text(path, lang="eng")
text = result["text"].lower()
print("FULL TEXT:", text[:500])
print()
for kw in DOCUMENT_KEYWORDS["Government_Challan"]:
    pattern = r"\b" + re.escape(kw) + r"\b"
    if re.search(pattern, text):
        print(f"  [Government_Challan] matched: {kw!r}")
for kw in DOCUMENT_KEYWORDS["Supermarket_Bill"]:
    pattern = r"\b" + re.escape(kw) + r"\b"
    if re.search(pattern, text):
        print(f"  [Supermarket_Bill] matched: {kw!r}")
