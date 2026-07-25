import sys
sys.path.insert(0, '.')
from app.database.session import SessionLocal
from app.models.document import Document
from app.ai_engine.classification.classifier import classify, DOCUMENT_KEYWORDS

db = SessionLocal()
doc = db.query(Document).filter(Document.id == 7).first()
text = doc.extracted_text or ""

with open("recheck_7.txt", "w", encoding="utf-8") as f:
    f.write(f"FILE: {doc.original_filename}\n\n")
    f.write("--- NEW CLASSIFICATION ---\n")
    f.write(str(classify(text)) + "\n\n")
    f.write("--- AADHAAR KEYWORD HITS (after fix) ---\n")
    lowered = text.lower()
    for kw in DOCUMENT_KEYWORDS.get("Aadhaar", []):
        if kw.lower() in lowered:
            f.write(f"MATCHED: {kw!r}\n")
    f.write("\n--- FULL TEXT ---\n")
    f.write(text)

db.close()
print("done")
