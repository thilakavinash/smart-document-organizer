"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class DocumentBase(BaseModel):
    original_filename: str
    new_filename: Optional[str] = None
    document_type: str = "Unclassified"
    person_name: Optional[str] = None
    aadhaar_number: Optional[str] = None
    pan_number: Optional[str] = None
    passport_number: Optional[str] = None
    account_number: Optional[str] = None
    bill_number: Optional[str] = None
    bank_name: Optional[str] = None
    statement_period: Optional[str] = None
    due_date: Optional[str] = None
    organization: Optional[str] = None
    address: Optional[str] = None
    folder_location: Optional[str] = None


class DocumentOut(DocumentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    extracted_text: Optional[str] = None
    sha256_hash: Optional[str] = None
    is_duplicate: bool = False
    duplicate_of_id: Optional[int] = None
    confidence_score: float = 0.0
    ocr_confidence: Optional[float] = None

    # LLM fallback audit trail - additive, existing consumers can ignore these
    llm_used: bool = False
    llm_provider: Optional[str] = None
    llm_confidence: Optional[float] = None
    llm_reasoning: Optional[str] = None
    original_rule_confidence: Optional[float] = None
    final_confidence: Optional[float] = None
    classification_changed: bool = False

    upload_date: datetime
    processed_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[DocumentOut]


class DashboardStats(BaseModel):
    total_files: int
    processed_files: int
    aadhaar: int
    pan: int
    passports: int
    driving_licenses: int
    bank_statements: int
    electricity_bills: int
    water_bills: int
    gas_bills: int
    salary_slips: int
    medical_reports: int
    insurance: int
    tax_documents: int
    property_documents: int
    invoices: int
    receipts: int
    duplicates: int
    unclassified: int
    by_type: dict[str, int]
    monthly_trend: list[dict]


class UploadResponse(BaseModel):
    batch_id: str
    files_received: int
    message: str


class ProcessResponse(BaseModel):
    batch_id: str
    total_processed: int
    duplicates_found: int
    failed: int
    message: str