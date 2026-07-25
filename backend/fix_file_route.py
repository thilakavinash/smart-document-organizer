path = r"app\api\documents.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

old_route = """@router.get("/documents/{document_id}/file")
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
    )"""

new_route = """@router.get("/documents/{document_id}/file")
def get_document_file(document_id: int, download: bool = Query(False), db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    if not doc.folder_location or not Path(doc.folder_location).exists():
        raise HTTPException(404, "File not found on disk. It may have been moved or deleted outside the app.")
    return FileResponse(
        doc.folder_location,
        filename=doc.new_filename or doc.original_filename,
        content_disposition_type="attachment" if download else "inline",
    )"""

if old_route not in content:
    print("OLD ROUTE NOT FOUND - aborting")
else:
    content = content.replace(old_route, new_route, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("documents.py updated.")
