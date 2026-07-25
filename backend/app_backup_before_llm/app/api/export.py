"""
Export endpoint - download document metadata as CSV or Excel.
"""
import io
import re
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from app.database.session import get_db
from app.models.document import Document
from fastapi.responses import FileResponse
from pathlib import Path
import zipfile
import tempfile
from fastapi.responses import FileResponse
from app.config import settings
router = APIRouter()


def _documents_dataframe(db: Session, document_type: str | None) -> pd.DataFrame:
    query = db.query(Document)
    if document_type:
        query = query.filter(Document.document_type == document_type)
    docs = query.all()

    rows = [{
        "ID": d.id,
        "Original Filename": d.original_filename,
        "New Filename": d.new_filename,
        "Document Type": d.document_type,
        "Person Name": d.person_name,
        "Bank Name": d.bank_name,
        "Aadhaar Number": d.aadhaar_number,
        "PAN Number": d.pan_number,
        "Passport Number": d.passport_number,
        "Account Number": d.account_number,
        "Bill Number": d.bill_number,
        "Due Date": d.due_date,
        "Folder Location": d.folder_location,
        "Is Duplicate": d.is_duplicate,
        "Confidence Score": d.confidence_score,
        "Upload Date": d.upload_date,
    } for d in docs]

    return pd.DataFrame(rows)


@router.get("/export/csv")
def export_csv(db: Session = Depends(get_db), document_type: str | None = Query(None)):
    df = _documents_dataframe(db, document_type)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=documents_export.csv"},
    )


@router.get("/export/excel")
def export_excel(db: Session = Depends(get_db), document_type: str | None = Query(None)):
    df = _documents_dataframe(db, document_type)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Documents")
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=documents_export.xlsx"},
    )
def _build_master_index(db: Session) -> pd.DataFrame:
    """Master index sorted alphabetically by document type, then person name, then filename."""
    docs = db.query(Document).all()

    rows = [{
        "Document Type": d.document_type or "Unclassified",
        "Person Name": d.person_name or "",
        "New Filename": d.new_filename,
        "Original Filename": d.original_filename,
        "Bank Name": d.bank_name or "",
        "Bill Number": d.bill_number or "",
        "Aadhaar Number": d.aadhaar_number or "",
        "PAN Number": d.pan_number or "",
        "Passport Number": d.passport_number or "",
        "Due Date": d.due_date or "",
        "Is Duplicate": d.is_duplicate,
        "Folder Location": d.folder_location,
    } for d in docs]

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(
            by=["Document Type", "Person Name", "New Filename"],
            key=lambda col: col.str.lower() if col.dtype == "object" else col,
            na_position="last",
        ).reset_index(drop=True)
    return df


TEXT_FORMAT_COLUMNS = {
    "Bill Number", "Aadhaar Number", "PAN Number",
    "Passport Number", "Account Number",
}


def write_master_index_to_disk(db: Session) -> dict:
    """Regenerates processed_documents/INDEX.csv AND INDEX.xlsx. Call after every process run."""
    df = _build_master_index(db)
    base = Path(settings.PROCESSED_DIR)
    base.mkdir(parents=True, exist_ok=True)

    csv_path = base / "INDEX.csv"
    df.to_csv(csv_path, index=False)

    xlsx_path = base / "INDEX.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Master Index")
        ws = writer.sheets["Master Index"]

        # Bold header + frozen top row + autofilter
        header_fill = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")
        for col_idx, col_name in enumerate(df.columns, start=1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = Font(bold=True)
            cell.fill = header_fill

        ws.freeze_panes = "A2"
        if not df.empty:
            ws.auto_filter.ref = f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}"

        # Force ID-like columns to TEXT format so Excel doesn't mangle long numbers
        # into scientific notation (e.g. Aadhaar/PAN/account numbers)
        for col_idx, col_name in enumerate(df.columns, start=1):
            if col_name in TEXT_FORMAT_COLUMNS:
                for row_idx in range(2, len(df) + 2):
                    ws.cell(row=row_idx, column=col_idx).number_format = "@"

        # Reasonable auto column widths
        for col_idx, col_name in enumerate(df.columns, start=1):
            max_len = max(
                [len(str(col_name))] + [len(str(v)) for v in df[col_name].astype(str)]
            )
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 40)

    return {"csv": str(csv_path), "xlsx": str(xlsx_path)}

@router.get("/export/master-index")
def export_master_index(db: Session = Depends(get_db)):
    df = _build_master_index(db)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=master_index.csv"},
    )
@router.get("/export/master-index-excel")
def export_master_index_excel(db: Session = Depends(get_db)):
    paths = write_master_index_to_disk(db)
    return FileResponse(
        paths["xlsx"],
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="master_index.xlsx",
    )
@router.get("/export/download-organized")
def download_organized_zip(db: Session = Depends(get_db)):
    """Zips the entire processed_documents folder and streams it for download."""
    processed_dir = Path(settings.PROCESSED_DIR)

    if not processed_dir.exists() or not any(processed_dir.rglob("*")):
        raise HTTPException(404, "No organized documents found yet.")

    # Write zip to a temp file
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    tmp.close()

    with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in processed_dir.rglob("*"):
            if file_path.is_file():
                arcname = file_path.relative_to(processed_dir)
                zf.write(file_path, arcname)

    return FileResponse(
        tmp.name,
        media_type="application/zip",
        filename="organized_documents.zip",
    )


@router.get("/export/download-by-type")
def download_by_type_zip(document_type: str = Query(...), db: Session = Depends(get_db)):
    """Zips only the files belonging to a specific document_type and streams it for download."""
    docs = db.query(Document).filter(Document.document_type == document_type).all()
    if not docs:
        raise HTTPException(404, f"No documents found for type '{document_type}'.")

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    tmp.close()

    added = 0
    with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zf:
        used_names = set()
        for d in docs:
            if not d.folder_location:
                continue
            file_path = Path(d.folder_location)
            if not file_path.is_file():
                continue
            arcname = file_path.name
            if arcname in used_names:
                arcname = f"{file_path.stem}_{d.id}{file_path.suffix}"
            used_names.add(arcname)
            zf.write(file_path, arcname)
            added += 1

    if added == 0:
        Path(tmp.name).unlink(missing_ok=True)
        raise HTTPException(
            404,
            f"Found {len(docs)} document(s) of type '{document_type}' but none exist on disk.",
        )

    safe_type = re.sub(r"[^A-Za-z0-9_-]", "_", document_type)
    return FileResponse(
        tmp.name,
        media_type="application/zip",
        filename=f"{safe_type}_documents.zip",
    )
