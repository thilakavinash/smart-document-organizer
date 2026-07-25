import sys
sys.path.insert(0, '.')
from app.database.session import SessionLocal
from app.models.document import Document
from app.ai_engine.classification.classifier import classify

db = SessionLocal()
doc = db.query(Document).filter(Document.id == 342).first()
text = doc.extracted_text or ""
db.close()

result = classify(text)
with open("recheck_342.txt", "w", encoding="utf-8") as f:
    f.write(str(result))

print(result)
