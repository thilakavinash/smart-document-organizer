path = r"app\api\documents.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

anchor = """@router.delete("/documents/{document_id}")"""

new_route = """@router.get("/documents/{document_id}/file")
def get_document_file(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    if not doc.folder_location or not Path(doc.folder_location).exists():
        raise HTTPException(404, "File not found on disk. It may have been moved or deleted outside the app.")
    return FileResponse(
        doc.folder_location,
        filename=doc.new_filename or doc.original_filename,
        content_disposition_type="inline",
    )


"""

if anchor not in content:
    print("ANCHOR NOT FOUND - aborting")
else:
    content = content.replace(anchor, new_route + anchor, 1)
    # add FileResponse import
    old_import = "from fastapi import APIRouter, Depends, HTTPException, Query"
    new_import = old_import + "\nfrom fastapi.responses import FileResponse"
    if old_import in content:
        content = content.replace(old_import, new_import, 1)
    else:
        print("IMPORT LINE NOT FOUND - check manually")

    if content != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print("File updated successfully.")
    else:
        print("No changes made.")
