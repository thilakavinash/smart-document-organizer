import sys
sys.path.insert(0, '.')
from app.database.session import SessionLocal
from app.models.document import Document
from app.ai_engine.classification.classifier import DOCUMENT_KEYWORDS

db = SessionLocal()
doc = db.query(Document).filter(Document.id == 342).first()
text = doc.extracted_text or ""

with open("aadhaar_falsepos_check.txt", "w", encoding="utf-8") as f:
    f.write(f"FILE: {doc.original_filename}\n")
    f.write(f"TYPE: {doc.document_type} | CONF: {doc.confidence_score}\n\n")
    f.write("--- FULL TEXT ---\n")
    f.write(text + "\n\n")

    lowered = text.lower()
    f.write("--- AADHAAR KEYWORD HITS ---\n")
    for kw in DOCUMENT_KEYWORDS.get("Aadhaar", []):
        if kw.lower() in lowered:
            f.write(f"MATCHED: {kw!r}\n")

db.close()
print("done")
