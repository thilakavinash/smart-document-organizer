"""Extracts uploaded ZIP archives safely (guards against zip-slip and oversized archives)."""
import zipfile
from pathlib import Path
from app.config import settings


def safe_extract_zip(zip_path: str, extract_to: str) -> list[str]:
    """Extracts a zip, returns list of extracted file paths. Rejects path traversal and oversize archives."""
    extracted_paths = []
    target_dir = Path(extract_to).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()

        if len(infos) > settings.MAX_FILES_PER_ZIP:
            raise ValueError(f"ZIP contains too many files (max {settings.MAX_FILES_PER_ZIP})")

        total_uncompressed = sum(i.file_size for i in infos)
        if total_uncompressed > settings.MAX_ZIP_UNCOMPRESSED_MB * 1024 * 1024:
            raise ValueError(f"ZIP uncompressed size exceeds {settings.MAX_ZIP_UNCOMPRESSED_MB}MB limit")

        for info in infos:
            if info.is_dir():
                continue

            # zip-slip guard: resolved path must stay inside target_dir
            dest_path = (target_dir / info.filename).resolve()
            if not str(dest_path).startswith(str(target_dir)):
                continue  # skip suspicious entry

            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as source, open(dest_path, "wb") as out:
                out.write(source.read())
            extracted_paths.append(str(dest_path))

    return extracted_paths