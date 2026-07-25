"""
Process endpoint - background processing with parallel OCR workers.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database.session import get_db, SessionLocal
from app.models.document import Document
from app.api.export import write_master_index_to_disk
from app.ai_engine.ocr.ocr_service import extract_with_fallback
from app.ai_engine.classification.classifier import classify
from app.ai_engine.ner.extractor import extract_metadata
from app.ai_engine.duplicates.duplicate_detector import compute_file_hash, find_duplicate
from app.ai_engine.renaming.renamer import build_filename, ensure_unique
from app.ai_engine.folder_manager.folder_manager import place_file, list_existing_filenames, resolve_folder
from app.jobs import create_job, update_job, finish_job, fail_job, get_job

router = APIRouter()
_db_lock = threading.Lock()


def _process_single_file(file_path: Path, existing_docs: list, batch_id: str, index: int, total: int) -> dict:
    """Process one file in a thread — OCR, classify, extract, rename, file."""
    db = SessionLocal()
    try:
        update_job(batch_id,
            current_file=file_path.name,
            message=f"Processing {index} of {total}: {file_path.name}"
        )

        result = extract_with_fallback(str(file_path))
        ocr_result = result["ocr_result"]
        text = ocr_result.get("text", "")
        ocr_confidence = ocr_result.get("confidence", 0.0)

        classification = result["classification"]
        metadata = result["metadata"]
        file_hash = compute_file_hash(str(file_path))

        with _db_lock:
            duplicate_match = find_duplicate(file_hash, text, existing_docs)

        is_duplicate = duplicate_match is not None

        new_filename = build_filename(
            document_type=classification["document_type"],
            person_name=metadata["person_name"],
            bank_name=classification.get("bank_name"),
            dates_found=metadata.get("dates_found", []),
            original_filename=file_path.name,
        )

        target_folder = resolve_folder(
            classification["document_type"],
            classification.get("bank_name"),
            is_duplicate
        )

        with _db_lock:
            existing_names = list_existing_filenames(target_folder)
            new_filename = ensure_unique(new_filename, existing_names)

        final_path = place_file(
            str(file_path),
            classification["document_type"],
            classification.get("bank_name"),
            new_filename,
            is_duplicate=is_duplicate,
        )

        doc = Document(
            original_filename=file_path.name,
            new_filename=new_filename,
            document_type=classification["document_type"],
            person_name=metadata["person_name"],
            aadhaar_number=metadata["aadhaar_number"],
            pan_number=metadata["pan_number"],
            passport_number=metadata["passport_number"],
            account_number=metadata["account_number"],
            bill_number=metadata["bill_number"],
            bank_name=classification.get("bank_name"),
            due_date=metadata["due_date"],
            folder_location=final_path,
            extracted_text=text,
            sha256_hash=file_hash,
            is_duplicate=is_duplicate,
            duplicate_of_id=duplicate_match["id"] if duplicate_match else None,
            confidence_score=classification["confidence"],
            ocr_confidence=ocr_confidence,
            llm_used=classification.get("llm_used", False),
            llm_provider=classification.get("llm_provider"),
            llm_confidence=classification.get("llm_confidence"),
            llm_reasoning=classification.get("llm_reasoning"),
            original_rule_confidence=classification.get("original_rule_confidence"),
            final_confidence=classification.get("final_confidence"),
            classification_changed=classification.get("classification_changed", False),
        )

        with _db_lock:
            db.add(doc)
            db.commit()
            db.refresh(doc)
            existing_docs.append({
                "id": doc.id,
                "sha256_hash": file_hash,
                "extracted_text": text
            })

        return {"success": True, "duplicate": is_duplicate}

    except Exception as e:
        try:
            db.rollback()
        except Exception:
            pass
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def _process_worker(batch_id: str, files: list[Path]):
    """Background thread — sequential processing with fast OCR."""
    db = SessionLocal()
    processed = duplicates_found = failed = 0

    try:
        existing_docs = [
            {"id": d.id, "sha256_hash": d.sha256_hash, "extracted_text": d.extracted_text}
            for d in db.query(Document).all()
        ]

        total = len(files)
        update_job(batch_id, total=total, status="running")

        # Parallel processing: use _process_single_file (already thread-safe)
        # with ThreadPoolExecutor. Each worker gets its own DB session.
        import os as _os
        max_workers = min(6, max(1, _os.cpu_count() // 2))

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {
                executor.submit(
                    _process_single_file,
                    file_path, existing_docs, batch_id, i + 1, total
                ): file_path
                for i, file_path in enumerate(files)
            }

            for future in as_completed(future_to_file):
                try:
                    r = future.result()
                    if r.get("success"):
                        if r.get("duplicate"):
                            duplicates_found += 1
                        processed += 1
                    else:
                        failed += 1
                except Exception as _e:
                    failed += 1
                update_job(batch_id, processed=processed,
                    message=f"Completed {processed + failed} of {total}")

        write_master_index_to_disk(db)
        finish_job(batch_id, processed, duplicates_found, failed)

    except Exception as e:
        fail_job(batch_id, str(e))
    finally:
        db.close()

@router.post("/process/{batch_id}")
def process_batch(batch_id: str, db: Session = Depends(get_db)):
    batch_dir = Path(settings.UPLOAD_DIR) / batch_id

    if not batch_dir.exists():
        raise HTTPException(404, "Batch not found — did you upload it first?")

    files = [p for p in batch_dir.rglob("*") if p.is_file()]
    if not files:
        raise HTTPException(400, "Batch directory is empty")

    # Create job and start background thread — returns immediately
    create_job(batch_id, len(files))

    thread = threading.Thread(
        target=_process_worker,
        args=(batch_id, files),
        daemon=True
    )
    thread.start()

    return {
        "batch_id": batch_id,
        "status": "started",
        "total_files": len(files),
        "message": f"Processing {len(files)} files in background.",
    }


@router.get("/job/{batch_id}/status")
def get_job_status(batch_id: str):
    job = get_job(batch_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job