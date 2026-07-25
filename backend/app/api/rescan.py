from pathlib import Path
"""
Rescan endpoint - re-runs classification + NER on already-processed documents
using their stored extracted_text, without re-uploading or re-OCRing.
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.document import Document
from app.ai_engine.classification.classifier import classify
from app.ai_engine.ner.extractor import extract_metadata
from app.ai_engine.renaming.renamer import build_filename, ensure_unique
from app.ai_engine.folder_manager.folder_manager import place_file, list_existing_filenames, resolve_folder
from app.ai_engine.llm.llm_classifier import maybe_apply_llm_fallback

router = APIRouter()


def _rescan_one(doc: Document, db: Session) -> dict:
    text = doc.extracted_text or ""
    if not text.strip():
        return {"id": doc.id, "changed": False, "reason": "no extracted_text stored"}
    if not doc.folder_location or not Path(doc.folder_location).exists():
        return {"id": doc.id, "changed": False, "reason": f"source file missing on disk: {doc.folder_location}"}

    classification = classify(text)
    metadata = extract_metadata(text)

    # Same LLM fallback gate/merge used by the OCR pipeline (see
    # ocr_service.extract_with_fallback). This path has no image to re-OCR -
    # it only reclassifies already-stored text - but low-confidence results
    # here should get the same LLM fallback treatment for consistency.
    classification, metadata = maybe_apply_llm_fallback(text, classification, metadata)

    old_type = doc.document_type
    new_type = classification["document_type"]

    old_person_name = doc.person_name

    doc.document_type = new_type
    doc.person_name = metadata["person_name"]
    doc.aadhaar_number = metadata["aadhaar_number"]
    doc.pan_number = metadata["pan_number"]
    doc.passport_number = metadata["passport_number"]
    doc.account_number = metadata["account_number"]
    doc.bill_number = metadata["bill_number"]
    doc.bank_name = classification.get("bank_name")
    doc.due_date = metadata["due_date"]
    doc.confidence_score = classification["confidence"]
    doc.llm_used = classification.get("llm_used", False)
    doc.llm_provider = classification.get("llm_provider")
    doc.llm_confidence = classification.get("llm_confidence")
    doc.llm_reasoning = classification.get("llm_reasoning")
    doc.original_rule_confidence = classification.get("original_rule_confidence")
    doc.final_confidence = classification.get("final_confidence")
    doc.classification_changed = classification.get("classification_changed", False)

    moved = False
    name_changed = metadata["person_name"] != old_person_name
    if new_type != old_type or name_changed:
        new_filename = build_filename(
            document_type=new_type,
            person_name=metadata["person_name"],
            bank_name=classification.get("bank_name"),
            dates_found=metadata.get("dates_found", []),
            original_filename=doc.original_filename,
        )
        target_folder = resolve_folder(new_type, classification.get("bank_name"), doc.is_duplicate)
        existing_names = list_existing_filenames(target_folder)
        new_filename = ensure_unique(new_filename, existing_names)

        final_path = place_file(
            doc.folder_location,
            new_type,
            classification.get("bank_name"),
            new_filename,
            is_duplicate=doc.is_duplicate,
        )
        doc.new_filename = new_filename
        doc.folder_location = final_path
        moved = True

    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "id": doc.id,
        "changed": True,
        "old_type": old_type,
        "new_type": new_type,
        "moved_file": moved,
        "new_folder_location": doc.folder_location,
        "llm_used": doc.llm_used,
        "llm_provider": doc.llm_provider,
    }


@router.post("/rescan/{document_id}")
def rescan_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    return _rescan_one(doc, db)


@router.post("/rescan-all")
def rescan_all(db: Session = Depends(get_db)):
    docs = db.query(Document).all()
    results = []
    for d in docs:
        try:
            results.append(_rescan_one(d, db))
        except Exception as e:
            db.rollback()
            results.append({"id": d.id, "changed": False, "reason": f"error: {e}"})
    changed = sum(1 for r in results if r.get("changed") and r.get("old_type") != r.get("new_type"))
    return {
        "total": len(results),
        "reclassified": changed,
        "results": results,
    }
