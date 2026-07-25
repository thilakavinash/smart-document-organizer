"""
Folder Manager
--------------
Decides the destination folder for a processed document and physically moves/copies
the file there. Folder structure:

  processed_documents/
    Aadhaar/
    PAN/
    Bank_Statement/HDFC/
    Bank_Statement/Others/
    Electricity_Bill/
    Duplicates/          <- flagged duplicates go here instead, never overwritten
    Unclassified/
"""
import shutil
from pathlib import Path

from app.config import settings


def resolve_folder(document_type: str, bank_name: str | None, is_duplicate: bool) -> Path:
    base = Path(settings.PROCESSED_DIR)

    if is_duplicate:
        return base / "Duplicates"

    if document_type == "Bank_Statement":
        sub = bank_name if bank_name else "Others"
        return base / "Bank_Statement" / sub

    return base / document_type


def list_existing_filenames(folder: Path) -> set[str]:
    if not folder.exists():
        return set()
    return {p.name for p in folder.iterdir() if p.is_file()}


def place_file(source_path: str, document_type: str, bank_name: str | None,
                new_filename: str, is_duplicate: bool = False) -> str:
    """
    Moves the file from source_path into the resolved folder under new_filename.
    Returns the final absolute path as a string.
    """
    folder = resolve_folder(document_type, bank_name, is_duplicate)
    folder.mkdir(parents=True, exist_ok=True)

    destination = folder / new_filename

    # Use copy then remove rather than os.rename to safely handle cross-drive moves on Windows
    shutil.copy2(source_path, destination)
    Path(source_path).unlink(missing_ok=True)

    return str(destination.resolve())