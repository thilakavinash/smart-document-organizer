from app.ai_engine.ocr.ocr_service import extract_text

path = r"processed_documents\Electricity_Bill\Electricity_Bill_4103773_4103773_lms_20260619122751403.jpeg"
result = extract_text(path, lang="eng")
print("ENG TEXT:", result["text"][:300])
print("ENG CONF:", result["confidence"])

result2 = extract_text(path, lang="eng+hin+mar+tam+tel+kan+guj+ben")
print()
print("MULTI TEXT:", result2["text"][:300])
print("MULTI CONF:", result2["confidence"])
