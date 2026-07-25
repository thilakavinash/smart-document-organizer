import re
from app.ai_engine.ocr.ocr_service import extract_with_fallback

path = r"processed_documents\Aadhaar\Aadhaar_PlatformServicesSonyLiv_Jan116.pdf"
result = extract_with_fallback(path)
text = result["ocr_result"]["text"].lower()

keywords = ["aadhaar", "aadhar", "aadhaae", "uidai", "uid number",
    "unique identification", "my aadhaar", "government of india",
    "proof of identity", "proof of identiry", "proof of identiery",
    "enrollment no", "enrolment no", "vid"]

for kw in keywords:
    pattern = r"\b" + re.escape(kw) + r"\b"
    if re.search(pattern, text):
        print(f"MATCHED: {kw!r}")
        m = re.search(pattern, text)
        start = max(0, m.start()-40)
        end = min(len(text), m.end()+40)
        print("Context:", text[start:end])
        print()
