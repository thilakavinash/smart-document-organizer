"""
Documents endpoint - list, filter, paginate, and fetch single documents.
"""
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
import shutil
from app.config import settings
from app.database.session import get_db
from app.models.document import Document
from app.schemas.document import DocumentOut, DocumentListResponse

router = APIRouter()


@router.get("/documents", response_model=DocumentListResponse)
def list_documents(
    db: Session = Depends(get_db),
    document_type: str | None = Query(None),
    person_name: str | None = Query(None),
    bank_name: str | None = Query(None),
    is_duplicate: bool | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=2000),
):
    query = db.query(Document)

    if document_type:
        query = query.filter(Document.document_type == document_type)
    if person_name:
        query = query.filter(Document.person_name.ilike(f"%{person_name}%"))
    if bank_name:
        query = query.filter(Document.bank_name == bank_name)
    if is_duplicate is not None:
        query = query.filter(Document.is_duplicate == is_duplicate)

    total = query.count()
    items = (
        query.order_by(Document.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return DocumentListResponse(total=total, page=page, page_size=page_size, items=items)


@router.get("/documents/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    return doc


@router.get("/documents/{document_id}/file")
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
    )


@router.delete("/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}
@router.delete("/documents")
def delete_all_documents(db: Session = Depends(get_db)):
    count = db.query(Document).delete()
    db.commit()
    return {"message": f"Deleted {count} document(s) from database"}
@router.post("/reset")
def reset_all(confirm: bool = False, db: Session = Depends(get_db)):
    """Wipes DB records + processed_documents/ + uploads/ for a clean slate.
    Requires ?confirm=true to actually run — prevents accidental wipes from Swagger UI clicks."""
    if not confirm:
        raise HTTPException(
            400,
            "This will permanently delete all documents and cannot be undone. "
            "Call again with ?confirm=true to proceed."
        )
    count = db.query(Document).delete()
    db.commit()
    for folder in [settings.PROCESSED_DIR, settings.UPLOAD_DIR]:
        p = Path(folder)
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True, exist_ok=True)
    return {"message": f"Reset complete. Deleted {count} DB records and cleared file storage."}