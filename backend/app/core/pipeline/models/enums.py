"""
DOCUMENTIQ Core Pipeline Enums

Shared enumerations used throughout the AI processing pipeline.

These enums provide a strongly typed contract between pipeline
modules and eliminate magic strings from the codebase.
"""

from enum import Enum


class ProcessingStatus(str, Enum):
    """Pipeline processing status."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"

class PipelineStage(str, Enum):
    """
    Processing stages within the DOCUMENTIQ pipeline.
    """

    UPLOAD = "upload"

    IMAGE_PROCESSING = "image_processing"

    PDF_PROCESSING = "pdf_processing"

    OCR = "ocr"

    LAYOUTLM = "layoutlm"

    OCR_POST_PROCESSING = "ocr_post_processing"

    DOCUMENT_METADATA = "document_metadata"

    VALIDATION = "validation"

    GEMINI = "gemini"

    DATABASE = "database"

    COMPLETED = "completed"

    FAILED = "failed"

class OCREngine(str, Enum):

    NATIVE_PDF = "native_pdf"

    PADDLEOCR = "paddleocr"

    TESSERACT = "tesseract"

    GEMINI_VISION = "gemini_vision"


class AIModel(str, Enum):
    """Supported AI models."""

    LAYOUTLMV3 = "layoutlmv3"
    LAYOUTXLM = "layoutxlm"
    GEMINI = "gemini"
    NONE = "none"


class ConfidenceLevel(str, Enum):
    """Confidence buckets."""

    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class DocumentCategory(str, Enum):
    """High-level document categories."""

    GOVERNMENT = "government"
    UTILITY = "utility"
    FINANCIAL = "financial"
    MEDICAL = "medical"
    INSURANCE = "insurance"
    BUSINESS = "business"
    EDUCATION = "education"
    TRAVEL = "travel"
    LEGAL = "legal"
    UNKNOWN = "unknown"


class DocumentType(str, Enum):
    """Supported document types."""

    AADHAAR = "aadhaar"
    PAN = "pan"
    PASSPORT = "passport"
    DRIVING_LICENSE = "driving_license"

    ELECTRICITY_BILL = "electricity_bill"
    WATER_BILL = "water_bill"
    GAS_BILL = "gas_bill"

    BANK_STATEMENT = "bank_statement"
    INVOICE = "invoice"
    RECEIPT = "receipt"
    SALARY_SLIP = "salary_slip"

    MEDICAL_REPORT = "medical_report"
    INSURANCE_POLICY = "insurance_policy"

    TAX_DOCUMENT = "tax_document"

    PROPERTY_DOCUMENT = "property_document"

    EDUCATION_CERTIFICATE = "education_certificate"

    UNKNOWN = "unknown"