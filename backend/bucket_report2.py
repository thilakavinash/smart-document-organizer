import json, re
from collections import Counter
from app.database.session import SessionLocal
from app.models.document import Document
from app.ai_engine.ner.extractor import extract_metadata

db = SessionLocal()
docs = db.query(Document).all()

buckets = Counter()
samples = {}

CAPS_SEQ_RE = re.compile(r"\b([A-Z]{2,}(?:\s+[A-Z]{2,}){1,3})\b")

for doc in docs:
    text = doc.extracted_text or ""
    if not text.strip():
        buckets["NO_TEXT"] += 1
        continue
    meta = extract_metadata(text)
    name = meta.get("person_name")
    bad = (not name) or (name.strip().lower() in {"mr","mrs","ms","dr","shri","smt"})
    if not bad:
        continue

    dt = doc.document_type or "UNKNOWN"
    if re.search(r"\bName\b", text, re.IGNORECASE):
        b = f"{dt}: has Name word, regex missed"
    else:
        caps_matches = CAPS_SEQ_RE.findall(text)
        if caps_matches:
            b = f"{dt}: all-caps candidate exists in FULL text"
        else:
            b = f"{dt}: truly no name-like text found"

    buckets[b] += 1
    key = b
    if key not in samples:
        samples[key] = []
    if len(samples[key]) < 3:
        samples[key].append({"id": doc.id, "text": text[:600]})

db.close()

print("=== BUCKET COUNTS ===")
for b, c in buckets.most_common(40):
    print(f"{c:4d}  {b}")

print()
print("=== SAMPLES FROM TOP BUCKETS ===")
top_buckets = [b for b, c in buckets.most_common(6)]
for b in top_buckets:
    print()
    print("###", b)
    for s in samples.get(b, []):
        sid = s["id"]
        stext = s["text"]
        print("  id", sid, ":", repr(stext))
