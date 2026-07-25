import sys
sys.path.insert(0, '.')
from app.database.session import SessionLocal
from app.models.document import Document
from app.ai_engine.classification.classifier import classify

db = SessionLocal()
ids_to_check = [7, 207, 225, 589, 737]
with open("gst_recheck.txt", "w", encoding="utf-8") as f:
    for doc_id in ids_to_check:
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if doc:
            result = classify(doc.extracted_text or "")
            f.write(f"id={doc_id} | {doc.original_filename} -> {result}\n")
db.close()
print("done")
