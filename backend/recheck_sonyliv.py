from app.ai_engine.ocr.ocr_service import extract_with_fallback

path = r"processed_documents\Aadhaar\Aadhaar_PlatformServicesSonyLiv_Jan116.pdf"
result = extract_with_fallback(path)
print("TEXT:", result["ocr_result"]["text"][:500])
print("CLASSIFIED:", result["classification"])
