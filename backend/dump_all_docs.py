import sys
sys.path.insert(0, '.')
from app.database.session import SessionLocal
from app.models.document import Document

db = SessionLocal()
docs = db.query(Document).all()

with open("all_docs_dump.txt", "w", encoding="utf-8") as f:
    for d in docs:
        snippet = (d.extracted_text or "")[:150].replace("\n", " ")
        f.write(f"{d.id} | {d.document_type} | conf={d.confidence_score} | {d.original_filename}\n")
        f.write(f"   text: {snippet}\n\n")

db.close()
print("done")
