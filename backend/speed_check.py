import time
from app.ai_engine.ocr.ocr_service import extract_with_fallback

path = r"processed_documents\Unclassified\Unclassified_Nov1986.jpg"
start = time.time()
result = extract_with_fallback(path)
elapsed = time.time() - start
print("Time:", round(elapsed, 2), "s")
print("DOC TYPE:", result["classification"]["document_type"])
print("CONFIDENCE:", result["classification"]["confidence"])
