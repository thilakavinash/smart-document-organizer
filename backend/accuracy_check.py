import json
from app.database.session import SessionLocal
from app.models.document import Document
from app.ai_engine.ner.extractor import extract_metadata

db = SessionLocal()
docs = db.query(Document).all()

report = []
for doc in docs:
    text = doc.extracted_text or ""
    if not text.strip():
        report.append({"id": doc.id, "issue": "NO_TEXT", "doc_type": doc.document_type})
        continue
    meta = extract_metadata(text)
    name = meta.get("person_name")
    issues = []
    if not name:
        issues.append("NO_NAME")
    elif name.strip().lower() in {"mr", "mrs", "ms", "dr", "shri", "smt"}:
        issues.append("NAME_IS_TITLE_ONLY")
    elif len(name.split()) == 1 and len(name) <= 3:
        issues.append("NAME_TOO_SHORT")
    if doc.document_type == "PAN" and not meta.get("pan_number"):
        issues.append("MISSING_PAN")
    if doc.document_type == "Aadhaar" and not meta.get("aadhaar_number"):
        issues.append("MISSING_AADHAAR")
    if doc.document_type == "Electricity_Bill" and not meta.get("bill_number") and not meta.get("account_number"):
        issues.append("MISSING_BILL_OR_ACCOUNT")
    if issues:
        report.append({
            "id": doc.id,
            "doc_type": doc.document_type,
            "issues": issues,
            "extracted_name": name,
            "text_snippet": text[:200]
        })

db.close()

print(f"Total docs: {len(docs)}")
print(f"Docs with issues: {len(report)}")
print(f"Accuracy estimate: {100 * (len(docs) - len(report)) / len(docs):.1f}%")
print()

with open("accuracy_report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print("Full report written to accuracy_report.json")
print()
print("--- First 15 issues ---")
for r in report[:15]:
    print(json.dumps(r, ensure_ascii=False))
