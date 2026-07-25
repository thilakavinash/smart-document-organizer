"""
Upload endpoint - accepts individual files or a ZIP archive.
Just stores raw files in UPLOAD_DIR under a batch_id; processing happens separately
via /api/process so large batches don't time out the upload request itself.
"""
import uuid
import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import settings
from app.schemas.document import UploadResponse
from app.services.file_validator import is_allowed_extension
from app.services.zip_handler import safe_extract_zip

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_files(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(400, "No files provided")

    batch_id = str(uuid.uuid4())
    batch_dir = Path(settings.UPLOAD_DIR) / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    received_count = 0

    for upload in files:
        suffix = Path(upload.filename).suffix.lower()
        dest_path = batch_dir / upload.filename

        # Save raw upload to disk first
        with open(dest_path, "wb") as out:
            shutil.copyfileobj(upload.file, out)

        # Detect ZIP by magic bytes, not just extension
        import zipfile
        is_zip = suffix == ".zip" or zipfile.is_zipfile(str(dest_path))
        if is_zip:
            try:
                extracted = safe_extract_zip(str(dest_path), str(batch_dir))
                dest_path.unlink(missing_ok=True)  # remove the zip itself, keep extracted files
                received_count += sum(1 for p in extracted if is_allowed_extension(p))
            except ValueError as exc:
                raise HTTPException(400, str(exc))
        elif is_allowed_extension(upload.filename):
            received_count += 1
        else:
            dest_path.unlink(missing_ok=True)  # discard unsupported file types silently

    if received_count == 0:
        raise HTTPException(400, "No supported files found in upload")

    return UploadResponse(
        batch_id=batch_id,
        files_received=received_count,
        message=f"{received_count} file(s) received and ready for processing",
    )