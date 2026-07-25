from app.ai_engine.ocr.ocr_service import extract_text
from app.ai_engine.classification.classifier import classify

path = r"processed_documents\Unclassified\Unclassified_Nov1986.jpg"
result = extract_text(path, lang="eng")
print("TEXT:", result["text"])
print("CONF:", result["confidence"])
print("CLASSIFIED:", classify(result["text"]))
