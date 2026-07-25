import re
from app.ai_engine.ocr.ocr_service import extract_text
from app.ai_engine.classification.keywords import DOCUMENT_KEYWORDS

files = [
    r"processed_documents\Unclassified\Unclassified_Apr2026_2.png",
    r"processed_documents\Unclassified\Unclassified_Jun2026_8.jpg",
    r"processed_documents\Unclassified\Unclassified_Feb2026.png",
]

for path in files:
    fname = path.split("\\")[-1]
    result = extract_text(path, lang="eng")
    text = result["text"].lower()
    print(f"--- {fname} ---")
    print("TEXT:", text[:200])
    for category, kws in DOCUMENT_KEYWORDS.items():
        hits = []
        for kw in kws:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text):
                hits.append(kw)
        if hits:
            print(f"  [{category}] matched: {hits}")
    print()
