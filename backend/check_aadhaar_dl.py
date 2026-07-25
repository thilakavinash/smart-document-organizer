from app.ai_engine.ocr.ocr_service import extract_text

files = [
    r"processed_documents\Unclassified\Unclassified_KumarSinghSaersyx_Apr1999.jpg",
    r"processed_documents\Unclassified\Unclassified_Pawarwenartte.jpg",
    r"processed_documents\Unclassified\Unclassified_Sep2018.jpeg",
]

for path in files:
    result = extract_text(path, lang="eng")
    print(f"--- {path.split(chr(92))[-1]} ---")
    print(result["text"])
    print()
