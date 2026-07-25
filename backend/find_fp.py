import re
from app.ai_engine.ocr.ocr_service import extract_text
from app.ai_engine.classification.keywords import DOCUMENT_KEYWORDS

files = [
    r"processed_documents\Unclassified\Unclassified_Feb2026_4.jpg",
    r"processed_documents\Unclassified\Unclassified_Mar2025_2.jpg",
    r"processed_documents\Unclassified\Unclassified_Apr2026.jpg",
    r"processed_documents\Unclassified\Unclassified_Jun2026_9.jpg",
    r"processed_documents\Unclassified\Unclassified_ArrearAmount_Jun2026.jpg",
    r"processed_documents\Unclassified\Unclassified_May2026_2.jpg",
]

for path in files:
    fname = path.split("\\")[-1]
    result = extract_text(path, lang="eng")
    text = result["text"].lower()
    print(f"--- {fname} ---")
    for category in ["Rent_Agreement", "Driving_License", "Shopping_Bill", "Hotel_Bill", "Supermarket_Bill"]:
        if category not in DOCUMENT_KEYWORDS:
            continue
        for kw in DOCUMENT_KEYWORDS[category]:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text):
                print(f"  [{category}] matched: {kw!r}")
    print()
