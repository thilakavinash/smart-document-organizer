"""
Process endpoint - background processing with parallel OCR workers.
"""
import cv2
import traceback

from app.core.pipeline.context import PipelineContext
from app.services.document_pipeline.service import (
    DocumentPipelineService,
)
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database.session import get_db, SessionLocal
from app.models.document import Document
from app.api.export import write_master_index_to_disk
from app.jobs import create_job, update_job, finish_job, fail_job, get_job

from app.core.pipeline.context import PipelineContext
from app.services.document_pipeline.service import DocumentPipelineService
from app.services.persistence.service import PersistenceService
from app.database.session import SessionLocal
from app.services.document_loader import DocumentLoader

router = APIRouter()
_db_lock = threading.Lock()


def _process_single_file(
    file_path: Path,
    existing_docs: list,
    batch_id: str,
    index: int,
    total: int,
) -> dict:

    try:

        update_job(
            batch_id,
            current_file=file_path.name,
            message=f"Processing {index} of {total}: {file_path.name}",
        )

        image = DocumentLoader.load(file_path)

        if image is None:
            return {
                "success": False,
                "error": "Unsupported image or PDF",
            }

        context = PipelineContext()

        context.document.filename = file_path.name
        context.document.file_path = str(file_path)
        context.artifacts.enhanced_image = image

        pipeline = DocumentPipelineService()

        context = pipeline.process(context)

        db = SessionLocal()

        try:
        
           print("========== BEFORE SAVE ==========")
         
        
           PersistenceService().save(
              context=context,
              db=db,
           )
         
           print("========== AFTER SAVE ==========")
        
        except Exception:
           
           print("========== SAVE ERROR ==========")
           traceback.print_exc()
           raise

        finally:       

           db.close()

        return {
            "success": True,
            "duplicate": False,
        }

    except Exception as ex:

        print("\n========== PIPELINE ERROR ==========")
        traceback.print_exc()
        print("====================================\n")

        return {
            "success": False,
            "error": str(ex),
        }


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
        max_workers = 1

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