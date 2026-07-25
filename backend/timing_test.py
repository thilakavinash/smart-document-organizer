import time
from app.ai_engine.ocr.ocr_service import extract_text

files = {
    "Marathi bill (multilingual)": r"processed_documents\Unclassified\Unclassified_Mar2012.jpg",
    "PAN card (clean English)": r"processed_documents\Unclassified\Unclassified_Nov1986.jpg",
}

for label, path in files.items():
    start = time.time()
    result = extract_text(path)
    elapsed = time.time() - start
    print(f"--- {label} ---")
    print(f"Time: {elapsed:.2f}s")
    print(f"Text length: {len(result['text'].strip())}")
    print(f"Confidence: {result['confidence']:.3f}")
    print()
