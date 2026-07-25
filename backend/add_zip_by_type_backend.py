path = r"app\api\export.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# --- 1. Fix missing imports: HTTPException and re ---
old_import = "from fastapi import APIRouter, Depends, Query"
new_import = "import re\nfrom fastapi import APIRouter, Depends, HTTPException, Query"
c1 = content.count(old_import)
print("import line found:", c1, "time(s)")
if c1 == 1:
    content = content.replace(old_import, new_import, 1)
else:
    print("ABORTED - import line not found exactly once")
    raise SystemExit

# --- 2. Append the new by-type zip endpoint at the end of the file ---
new_endpoint = '''

@router.get("/export/download-by-type")
def download_by_type_zip(document_type: str = Query(...), db: Session = Depends(get_db)):
    """Zips only the files belonging to a specific document_type and streams it for download."""
    docs = db.query(Document).filter(Document.document_type == document_type).all()
    if not docs:
        raise HTTPException(404, f"No documents found for type '{document_type}'.")

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    tmp.close()

    added = 0
    with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zf:
        used_names = set()
        for d in docs:
            if not d.folder_location:
                continue
            file_path = Path(d.folder_location)
            if not file_path.is_file():
                continue
            arcname = file_path.name
            if arcname in used_names:
                arcname = f"{file_path.stem}_{d.id}{file_path.suffix}"
            used_names.add(arcname)
            zf.write(file_path, arcname)
            added += 1

    if added == 0:
        Path(tmp.name).unlink(missing_ok=True)
        raise HTTPException(
            404,
            f"Found {len(docs)} document(s) of type '{document_type}' but none exist on disk.",
        )

    safe_type = re.sub(r"[^A-Za-z0-9_-]", "_", document_type)
    return FileResponse(
        tmp.name,
        media_type="application/zip",
        filename=f"{safe_type}_documents.zip",
    )
'''

if content.rstrip().endswith(new_endpoint.strip()):
    print("Endpoint already present, skipping append")
else:
    content = content.rstrip() + "\n" + new_endpoint
    print("Endpoint appended")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("export.py updated successfully.")
