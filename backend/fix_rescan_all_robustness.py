path = r"app\api\rescan.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

old_start = """def _rescan_one(doc: Document, db: Session) -> dict:
    text = doc.extracted_text or ""
    if not text.strip():
        return {"id": doc.id, "changed": False, "reason": "no extracted_text stored"}"""

new_start = """def _rescan_one(doc: Document, db: Session) -> dict:
    text = doc.extracted_text or ""
    if not text.strip():
        return {"id": doc.id, "changed": False, "reason": "no extracted_text stored"}
    if not doc.folder_location or not Path(doc.folder_location).exists():
        return {"id": doc.id, "changed": False, "reason": f"source file missing on disk: {doc.folder_location}"}"""

c1 = content.count(old_start)
print("_rescan_one start block found:", c1, "time(s)")
if c1 == 1:
    content = content.replace(old_start, new_start, 1)
else:
    print("ABORTED step 1")
    raise SystemExit

# ensure Path is imported
if "from pathlib import Path" not in content:
    content = "from pathlib import Path\\n" + content
    print("Added Path import")

old_loop = """    docs = db.query(Document).all()
    results = [_rescan_one(d, db) for d in docs]"""

new_loop = """    docs = db.query(Document).all()
    results = []
    for d in docs:
        try:
            results.append(_rescan_one(d, db))
        except Exception as e:
            db.rollback()
            results.append({"id": d.id, "changed": False, "reason": f"error: {e}"})"""

c2 = content.count(old_loop)
print("rescan_all loop found:", c2, "time(s)")
if c2 == 1:
    content = content.replace(old_loop, new_loop, 1)
else:
    print("ABORTED step 2")
    raise SystemExit

with open(path, "w", encoding="utf-8") as f:
    f.write(content)
print("rescan.py updated successfully.")
