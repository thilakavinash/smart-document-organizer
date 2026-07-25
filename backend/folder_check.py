import time
from app.ai_engine.ocr.ocr_service import extract_with_fallback
import os

test_files = [
    r"processed_documents\Electricity_Bill",
    r"processed_documents\Bank_Statement",
    r"processed_documents\Gas_Bill",
]

for folder in test_files:
    if not os.path.isdir(folder):
        print(f"MISSING FOLDER: {folder}")
        continue
    files = os.listdir(folder)
    if not files:
        print(f"EMPTY: {folder}")
        continue
    path = os.path.join(folder, files[0])
    start = time.time()
    result = extract_with_fallback(path)
    elapsed = time.time() - start
    print(f"--- {files[0]} ---")
    print("Time:", round(elapsed, 2), "s")
    print("DOC TYPE:", result["classification"]["document_type"])
    print("CONFIDENCE:", result["classification"]["confidence"])
    print()
