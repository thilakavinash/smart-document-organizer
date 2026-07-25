"""Document table — one row per processed file."""
from datetime import datetime
from sqlalchemy import String, Float, Boolean, DateTime, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    original_filename: Mapped[str] = mapped_column(String(500))
    new_filename: Mapped[str] = mapped_column(String(500), nullable=True)

    document_type: Mapped[str] = mapped_column(String(100), default="Unclassified", index=True)
    person_name: Mapped[str] = mapped_column(String(255), nullable=True, index=True)

    aadhaar_number: Mapped[str] = mapped_column(String(50), nullable=True)
    pan_number: Mapped[str] = mapped_column(String(50), nullable=True)
    passport_number: Mapped[str] = mapped_column(String(50), nullable=True)
    account_number: Mapped[str] = mapped_column(String(50), nullable=True)
    bill_number: Mapped[str] = mapped_column(String(50), nullable=True)

    bank_name: Mapped[str] = mapped_column(String(100), nullable=True)
    statement_period: Mapped[str] = mapped_column(String(100), nullable=True)
    due_date: Mapped[str] = mapped_column(String(50), nullable=True)
    organization: Mapped[str] = mapped_column(String(255), nullable=True)
    address: Mapped[str] = mapped_column(Text, nullable=True)

    folder_location: Mapped[str] = mapped_column(String(1000), nullable=True)
    extracted_text: Mapped[str] = mapped_column(Text, nullable=True)

    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=True, index=True)
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False)
    duplicate_of_id: Mapped[int] = mapped_column(Integer, nullable=True)

    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    ocr_confidence: Mapped[float] = mapped_column(Float, nullable=True)

    # --- LLM fallback audit trail (all nullable/defaulted so existing rows
    # and existing API consumers are unaffected) ---
    llm_used: Mapped[bool] = mapped_column(Boolean, default=False)
    llm_provider: Mapped[str] = mapped_column(String(50), nullable=True)
    llm_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    llm_reasoning: Mapped[str] = mapped_column(Text, nullable=True)
    original_rule_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    final_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    classification_changed: Mapped[bool] = mapped_column(Boolean, default=False)

    upload_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    processed_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )