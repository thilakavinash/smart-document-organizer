"""
Search endpoint - free-text search across filename, person name, document type,
extracted text, and ID numbers.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database.session import get_db
from app.models.document import Document
from app.schemas.document import DocumentListResponse

router = APIRouter()


@router.get("/search", response_model=DocumentListResponse)
def search_documents(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
):
    like = f"%{q}%"
    query = db.query(Document).filter(
        or_(
            Document.original_filename.ilike(like),
            Document.new_filename.ilike(like),
            Document.person_name.ilike(like),
            Document.document_type.ilike(like),
            Document.aadhaar_number.ilike(like),
            Document.pan_number.ilike(like),
            Document.passport_number.ilike(like),
            Document.account_number.ilike(like),
            Document.bill_number.ilike(like),
            Document.organization.ilike(like),
            Document.extracted_text.ilike(like),
        )
    )

    total = query.count()
    items = (
        query.order_by(Document.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return DocumentListResponse(total=total, page=page, page_size=page_size, items=items)