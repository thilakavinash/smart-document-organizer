"""
Dashboard endpoint - aggregate counts for the stats cards + charts on the frontend.

UPDATED: response shape now matches frontend's DashboardStats interface
(total_documents, duplicates, unclassified, types_found, accuracy,
document_types[], categories[], accuracy_series[], upload_history[],
recent_documents[]) instead of the old by_type/monthly_trend shape.
The old TYPE_FIELD_MAP fields are kept in the response too for backward
compatibility with anything still reading the old shape.
"""
from collections import Counter
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.document import Document

router = APIRouter()

TYPE_FIELD_MAP = {
    "Aadhaar": "aadhaar",
    "PAN": "pan",
    "Passport": "passports",
    "Driving_License": "driving_licenses",
    "Bank_Statement": "bank_statements",
    "Electricity_Bill": "electricity_bills",
    "Water_Bill": "water_bills",
    "Gas_Bill": "gas_bills",
    "Salary_Slip": "salary_slips",
    "Medical_Report": "medical_reports",
    "Insurance": "insurance",
    "Tax_Document": "tax_documents",
    "Property_Document": "property_documents",
    "Invoice": "invoices",
    "Receipt": "receipts",
}


def _doc_to_record(d: Document) -> dict:
    """Shared serializer matching frontend's DocumentRecord interface."""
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

def _avg_processing_time() -> float | None:
    from app.jobs import _jobs
    times = []
    for job in _jobs.values():
        if job.get("finished_at") and job.get("started_at") and job.get("processed", 0) > 0:
            duration = (job["finished_at"] - job["started_at"]).total_seconds()
            times.append(duration / job["processed"])
    return round(sum(times) / len(times), 2) if times else None

@router.get("/dashboard")
def get_dashboard_stats(db: Session = Depends(get_db)):
    docs = db.query(Document).all()
    total = len(docs)

    counts = Counter(d.document_type for d in docs)
    duplicates = sum(1 for d in docs if d.is_duplicate)
    unclassified = counts.get("unclassified", 0)

    stats_kwargs = {field: counts.get(doctype, 0) for doctype, field in TYPE_FIELD_MAP.items()}

    monthly: Counter = Counter()
    for d in docs:
        if d.created_at:
            key = d.created_at.strftime("%Y-%m-%d")
            monthly[key] += 1
    upload_history = [{"date": k, "count": v} for k, v in sorted(monthly.items())]

    document_types = [{"name": k, "count": v} for k, v in counts.most_common()]
    categories = document_types

    unclassified = counts.get("unclassified", 0)
    classified = total - unclassified

    accuracy = (
     (classified / total) * 100
     if total > 0
     else 0
  )
    confidences = [
    d.confidence_score
    for d in docs
    if d.confidence_score is not None
  ]
    avg_accuracy = (
    sum(confidences) / len(confidences)
    if confidences
    else 0.0
)
    ocr_confidences = [d.ocr_confidence for d in docs if d.ocr_confidence is not None]
    avg_ocr_conf = (sum(ocr_confidences) / len(ocr_confidences)) if ocr_confidences else 0.0

    recent_documents = [
        _doc_to_record(d)
        for d in sorted(docs, key=lambda x: x.created_at or datetime.min, reverse=True)[:10]
    ]

    return {
        "total_documents": total,
        "duplicates": duplicates,
        "unclassified": unclassified,
        "types_found": len(counts),
        "accuracy": round(accuracy, 1),
        "processing_time": _avg_processing_time(),
        "document_types": document_types,
        "categories": categories,
        "accuracy_series": [{"name": "OCR Confidence", "value": round(avg_ocr_conf, 3)},
                             {"name": "Classification Confidence", "value": round(avg_accuracy, 3)}],
        "upload_history": upload_history,
        "processing_trend": upload_history,
        "recent_documents": recent_documents,

        "total_files": total,
        "processed_files": total,
        "by_type": dict(counts),
        "monthly_trend": [{"month": k[:7], "count": v} for k, v in sorted(monthly.items())],
        **stats_kwargs,
    }


@router.get("/analytics")
def get_analytics(db: Session = Depends(get_db)):
    """Pipeline performance metrics for the Analytics page."""
    docs = db.query(Document).all()
    total = len(docs)

    counts = Counter(d.document_type for d in docs)
    unclassified = counts.get("unclassified", 0)
    classified = total - unclassified

    accuracy = (
    (classified / total) * 100
    if total > 0
    else 0
  )
    confidences = [
    d.confidence_score
    for d in docs
    if d.confidence_score is not None
  ]
    avg_accuracy = (
    sum(confidences) / len(confidences)
    if confidences
    else 0.0
)

    ocr_confidences = [d.ocr_confidence for d in docs if d.ocr_confidence is not None]
    avg_ocr_conf = (sum(ocr_confidences) / len(ocr_confidences)) if ocr_confidences else 0.0

    unclassified = sum(1 for d in docs if d.document_type == "unclassified")
    duplicates = sum(1 for d in docs if d.is_duplicate)

    unclassified_percent = (unclassified / total * 100) if total else 0.0
    duplicate_percent = (duplicates / total * 100) if total else 0.0

    monthly = Counter()

    for d in docs:
     if d.created_at:
         monthly[d.created_at.strftime("%Y-%m")] += 1 

    return {
     "accuracy": round(accuracy, 1),
     "ocr_confidence": round(avg_ocr_conf, 3),
     "unclassified_percent": round(unclassified_percent, 2),
     "duplicate_percent": round(duplicate_percent, 2),

     "top_types": [
         {"name": k, "count": v}
         for k, v in counts.most_common()
     ],

     "monthly_uploads": [
         {"month": k[:7], "count": v}
         for k, v in sorted(monthly.items())
     ],

     "classification_distribution": [
         {"name": k, "count": v}
         for k, v in counts.items()
     ],

     "confidence_distribution": [
         {"bucket": "0-20", "count": sum(0 <= (d.confidence_score or 0) < 0.2 for d in docs)},
         {"bucket": "20-40", "count": sum(0.2 <= (d.confidence_score or 0) < 0.4 for d in docs)},
         {"bucket": "40-60", "count": sum(0.4 <= (d.confidence_score or 0) < 0.6 for d in docs)},
         {"bucket": "60-80", "count": sum(0.6 <= (d.confidence_score or 0) < 0.8 for d in docs)},
         {"bucket": "80-100", "count": sum((d.confidence_score or 0) >= 0.8 for d in docs)},
     ],
 }