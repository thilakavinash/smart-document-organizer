import re
from app.ai_engine.ocr.ocr_service import extract_with_fallback

path = r"processed_documents\Driving_License\Driving_License_JioFiber.png"
result = extract_with_fallback(path)
text = result["ocr_result"]["text"].lower()

keywords = ["driving licence", "driving license", "dl no", "dl number",
    "transport", "motor vehicles", "licensing authority",
    "issue date", "validity", "blood group", "organ donor",
    "son of", "daughter of", "son/daughter", "ceger tomar"]

for kw in keywords:
    pattern = r"\b" + re.escape(kw) + r"\b"
    if re.search(pattern, text):
        m = re.search(pattern, text)
        start = max(0, m.start()-50)
        end = min(len(text), m.end()+50)
        print(f"MATCHED: {kw!r}")
        print("Context:", text[start:end])
        print()
