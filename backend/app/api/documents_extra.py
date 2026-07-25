"""
New endpoints to support the frontend's Duplicates, Unclassified, Rescan and
Reclassify features.
"""
from pathlib import Path

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.document import Document
from app.ai_engine.ocr.ocr_service import extract_with_fallback
from app.ai_engine.classification.classifier import classify
from app.ai_engine.duplicates.duplicate_detector import text_similarity

router = APIRouter()


def _doc_to_record(d: Document) -> dict:
    return {
        "id": d.id,
        "file_name": d.new_filename or d.original_filename,
        "original_filename": d.original_filename,
        "organized_filename": d.new_filename,
        "document_type": d.document_type,
        "category": d.document_type,
        "person_name": d.person_name,
        "id_number": (
            d.aadhaar_number or d.pan_number or d.passport_number
            or d.account_number or d.bill_number
        ),
        "confidence": d.confidence_score,
        "ocr_confidence": d.ocr_confidence,
        "is_duplicate": d.is_duplicate,
        "duplicate_of": d.duplicate_of_id,
        "upload_date": d.upload_date.isoformat() if d.upload_date else None,
        "created_at": d.created_at.isoformat() if d.created_at else None,
        "folder": d.folder_location,
        "ocr_text": d.extracted_text,
        "llm_used": d.llm_used,
        "llm_provider": d.llm_provider,
        "llm_confidence": d.llm_confidence,
        "llm_reasoning": d.llm_reasoning,
        "original_rule_confidence": d.original_rule_confidence,
        "final_confidence": d.final_confidence,
        "classification_changed": d.classification_changed,
    }


@router.get("/duplicates")
def get_duplicates(db: Session = Depends(get_db)):
    docs = db.query(Document).all()
    by_id = {d.id: d for d in docs}

    pairs = []
    for d in docs:
        if d.is_duplicate and d.duplicate_of_id and d.duplicate_of_id in by_id:
            original = by_id[d.duplicate_of_id]
            sim = 1.0
            if original.sha256_hash != d.sha256_hash:
                sim = text_similarity(original.extracted_text or "", d.extracted_text or "")
            pairs.append({
                "original": _doc_to_record(original),
                "duplicate": _doc_to_record(d),
                "similarity": round(sim, 3),
            })

    return {"items": pairs}


@router.get("/unclassified")
def get_unclassified(db: Session = Depends(get_db)):
    docs =(db.query(Document).filter(Document.document_type == "unclassified").all())
    return {"items": [_doc_to_record(d) for d in docs]}


@router.post("/rescan")
def rescan_document(id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(404, "Document not found")

    if not doc.folder_location or not Path(doc.folder_location).exists():
        raise HTTPException(
            400,
            f"Source file not found on disk at {doc.folder_location}. "
            "It may have been moved or deleted outside the app."
        )

    result = extract_with_fallback(doc.folder_location)
    ocr_result = result["ocr_result"]
    classification = result["classification"]
    metadata = result["metadata"]

    doc.extracted_text   = ocr_result.get("text", "")
    doc.ocr_confidence   = ocr_result.get("confidence", 0.0)
    doc.document_type    = classification["document_type"]
    doc.confidence_score = classification["confidence"]
    doc.bank_name        = classification.get("bank_name")
    doc.person_name      = metadata.get("person_name")
    doc.aadhaar_number   = metadata.get("aadhaar_number")
    doc.pan_number       = metadata.get("pan_number")
    doc.passport_number  = metadata.get("passport_number")
    doc.account_number   = metadata.get("account_number")
    doc.bill_number      = metadata.get("bill_number")
    doc.due_date         = metadata.get("due_date")
    doc.llm_used                 = classification.get("llm_used", False)
    doc.llm_provider              = classification.get("llm_provider")
    doc.llm_confidence            = classification.get("llm_confidence")
    doc.llm_reasoning             = classification.get("llm_reasoning")
    doc.original_rule_confidence  = classification.get("original_rule_confidence")
    doc.final_confidence          = classification.get("final_confidence")
    doc.classification_changed    = classification.get("classification_changed", False)

    db.commit()
    db.refresh(doc)

    return {"message": "Rescan complete", "document": _doc_to_record(doc)}


class ReclassifyRequest(BaseModel):
    id: int
    document_type: str | None = None


@router.post("/reclassify")
def reclassify_document(payload: ReclassifyRequest, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == payload.id).first()
    if not doc:
        raise HTTPException(404, "Document not found")

    if payload.document_type:
        doc.document_type = payload.document_type
        doc.confidence_score = 1.0
    else:
        classification = classify(doc.extracted_text or "")
        doc.document_type = classification["document_type"]
        doc.confidence_score = classification["confidence"]
        doc.bank_name = classification.get("bank_name")

    db.commit()
    db.refresh(doc)

    return {"message": "Reclassification complete", "document": _doc_to_record(doc)}