import re
from app.ai_engine.ocr.ocr_service import extract_with_fallback
from app.ai_engine.classification.keywords import DOCUMENT_KEYWORDS

path = r"processed_documents\Driving_License\Driving_License_JioFiber.png"
result = extract_with_fallback(path)
text = result["ocr_result"]["text"].lower()

for kw in DOCUMENT_KEYWORDS["Driving_License"]:
    pattern = r"\b" + re.escape(kw) + r"\b"
    m = re.search(pattern, text)
    if m:
        start = max(0, m.start()-50)
        end = min(len(text), m.end()+50)
        print(f"MATCHED: {kw!r}")
        print("Context:", text[start:end])
        print()
