from app.ai_engine.ocr.ocr_service import extract_with_fallback

path = r"processed_documents\Unclassified\Unclassified_4146886_4146886_20260618164536.jpg"
result = extract_with_fallback(path)
print("TEXT:", result["ocr_result"]["text"][:400])
print("CONF:", result["ocr_result"]["confidence"])
print("CLASSIFIED:", result["classification"])
