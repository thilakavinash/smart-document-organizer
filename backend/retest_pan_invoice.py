from app.ai_engine.ocr.ocr_service import extract_with_fallback

files = [
    r"processed_documents\Unclassified\Unclassified_Unclassified_4132339_4132339_20260618183.jpg",
    r"processed_documents\Unclassified\Unclassified_Unclassified_4156494_4156494_20260619115.jpg",
]

for path in files:
    try:
        result = extract_with_fallback(path)
        print(f"--- {path} ---")
        print("CLASSIFIED:", result["classification"])
        print()
    except Exception as e:
        print(f"ERROR on {path}: {e}")
