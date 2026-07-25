from app.ai_engine.ocr.ocr_service import extract_with_fallback, extract_text
from app.ai_engine.classification.classifier import classify

path = r"processed_documents\Unclassified\Unclassified_Jul2023.png"

# Check what the real pipeline produces
result = extract_with_fallback(path)
print("=== extract_with_fallback result ===")
print("TEXT:", result["ocr_result"]["text"][:400])
print("CLASSIFIED:", result["classification"])
print()

# Also check English-only directly, bypassing the two-stage logic
eng_result = extract_text(path, lang="eng")
print("=== English-only extract_text ===")
print("TEXT:", eng_result["text"][:400])
print("CONF:", eng_result["confidence"])
print("CLASSIFIED (eng text):", classify(eng_result["text"]))
