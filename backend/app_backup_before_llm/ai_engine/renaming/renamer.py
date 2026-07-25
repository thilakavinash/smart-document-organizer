"""
File Renamer
------------
Builds a clean, descriptive filename from extracted metadata, e.g.:
  Aadhaar_RaviKumar_2024.pdf
  Bank_Statement_HDFC_RaviKumar_Jan2024.pdf
  Electricity_Bill_RaviKumar_Mar2024.pdf

Falls back to Doctype_OriginalName.ext if not enough metadata was extracted.
Always sanitizes for filesystem safety and guarantees uniqueness within a folder.
"""
import re
from pathlib import Path


def _sanitize(value: str) -> str:
    value = re.sub(r"[^\w\s-]", "", value)
    value = re.sub(r"\s+", "", value)
    return value.strip("_")


def _extract_year_month(dates_found: list[str]) -> str | None:
    """Best-effort: take the first parseable date and return a short MonYYYY tag."""
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for raw in dates_found:
        parts = re.split(r"[\/\-.]", raw)
        if len(parts) == 3:
            day, month, year = parts[0], parts[1], parts[2]
            try:
                m = int(month)
                y = int(year)
                if y < 100:
                    y += 2000
                if 1 <= m <= 12:
                    return f"{months[m - 1]}{y}"
            except ValueError:
                continue
    return None


def build_filename(
    document_type: str,
    person_name: str | None,
    bank_name: str | None,
    dates_found: list[str],
    original_filename: str,
) -> str:
    ext = Path(original_filename).suffix.lower()
    parts = [document_type]

    if document_type == "Bank_Statement" and bank_name and bank_name != "Others":
        parts.append(_sanitize(bank_name))

    if person_name:
        parts.append(_sanitize(person_name))

    period = _extract_year_month(dates_found)
    if period:
        parts.append(period)

    if len(parts) == 1:
        # Not enough metadata - fall back to doctype + original name
        base = _sanitize(Path(original_filename).stem)
        parts.append(base[:40] if base else "Document")

    filename = "_".join(p for p in parts if p) + ext
    return filename


def ensure_unique(filename: str, existing_names: set[str]) -> str:
    """Append _2, _3, etc. if filename already exists in the target folder."""
    if filename not in existing_names:
        return filename

    stem = Path(filename).stem
    ext = Path(filename).suffix
    counter = 2
    while True:
        candidate = f"{stem}_{counter}{ext}"
        if candidate not in existing_names:
            return candidate
        counter += 1