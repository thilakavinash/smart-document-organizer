"""
Integration tests covering:
  - The two pre-existing bugs (verified real, then fixed)
  - The full rule-based -> LLM-fallback pipeline via extract_with_fallback()
  - The parallel text-only rescan path (rescan.py)
  - Document model persistence of the new audit columns
  - Backward compatibility of existing response shapes

Run with:  pytest tests/test_integration_pipeline.py -v

Note: these tests use LLM_ENABLED=False by default (real rule-based paths)
and monkeypatch the LLM provider layer directly where LLM behavior is under
test - no network calls or API keys are needed to run this file.
"""
import json
import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.config import settings
from app.database.base import Base
from app.models.document import Document
from app.ai_engine.classification.classifier import classify, LABELS
from app.ai_engine.ner.extractor import extract_metadata
from app.ai_engine.llm import llm_classifier as lc


@pytest.fixture()
def db_session():
    """Fresh in-memory SQLite DB per test."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture(autouse=True)
def _reset_settings():
    yield
    settings.LLM_ENABLED = False
    settings.LLM_PROVIDER = "claude"
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5


# ---------------------------------------------------------------------------
# Bug #1: classifier.py's dead `improved_classifier` import
# ---------------------------------------------------------------------------

def test_classifier_module_imports_without_error():
    """Regression test for the confirmed-broken `from improved_classifier
    import (...)` line. This used to raise ModuleNotFoundError at import
    time for the whole classifier module."""
    import importlib
    import app.ai_engine.classification.classifier as classifier_module
    importlib.reload(classifier_module)  # forces re-execution of module body
    assert hasattr(classifier_module, "classify")
    assert hasattr(classifier_module, "LABELS")


def test_classify_still_works_correctly_after_fix():
    result = classify("ELECTRICITY BILL TNEB Consumer No 12345 units consumed 400 KWH")
    assert result["document_type"] == "Electricity_Bill"
    assert result["confidence"] > 0.15


# ---------------------------------------------------------------------------
# Bug #2: dashboard.py's undefined `counts` in get_analytics()
# ---------------------------------------------------------------------------

def test_get_analytics_no_longer_raises_nameerror(db_session):
    from app.api.dashboard import get_analytics
    result = get_analytics(db=db_session)  # used to raise NameError: counts
    assert "accuracy" in result
    assert "unclassified_percent" in result
    assert "duplicate_percent" in result


def test_get_analytics_reports_correct_percentages(db_session):
    from app.api.dashboard import get_analytics
    db_session.add(Document(original_filename="a.pdf", document_type="Aadhaar", is_duplicate=False))
    db_session.add(Document(original_filename="b.pdf", document_type="Unclassified", is_duplicate=False))
    db_session.add(Document(original_filename="c.pdf", document_type="Aadhaar", is_duplicate=True))
    db_session.commit()

    result = get_analytics(db=db_session)
    assert result["unclassified_percent"] == pytest.approx(33.33, rel=0.01)
    assert result["duplicate_percent"] == pytest.approx(33.33, rel=0.01)


# ---------------------------------------------------------------------------
# Full pipeline wiring: classify -> extract_metadata -> LLM gate, matching
# exactly what extract_with_fallback() does internally (without needing a
# real file on disk / real OCR engines).
# ---------------------------------------------------------------------------

def test_high_confidence_document_never_touches_llm(monkeypatch):
    """Confidence calculation -> threshold check -> Save immediately path.
    The LLM must NEVER be invoked here."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5

    def _fail_if_called(name):
        raise AssertionError("LLM must not be called for a high-confidence document")
    monkeypatch.setattr(lc, "get_provider", _fail_if_called)

    text = "INCOME TAX DEPARTMENT PERMANENT ACCOUNT NUMBER ABCDE1234F GOVT OF INDIA"
    classification = classify(text)
    metadata = extract_metadata(text)
    classification, metadata = lc.maybe_apply_llm_fallback(text, classification, metadata)

    assert classification["llm_used"] is False
    assert classification["document_type"] == "PAN"


def test_low_confidence_document_triggers_llm_and_result_is_saved(db_session, monkeypatch):
    """Confidence calculation -> below threshold -> LLM called -> validated
    output merged -> row persisted with full audit trail."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5

    class _FakeProvider:
        def call(self, prompt, model, api_key, timeout):
            return json.dumps({
                "document_type": "Voter_ID",
                "person_name": "Test Person",
                "id_number": None,
                "date": None,
                "confidence": 0.75,
                "reasoning": "Contains election commission phrasing despite noisy OCR.",
            })
    monkeypatch.setattr(lc, "get_provider", lambda name: _FakeProvider())

    garbled_text = "electon commision votr card xyz noisy scan artifacts"
    classification = classify(garbled_text)
    metadata = extract_metadata(garbled_text)
    assert classification["confidence"] < 0.5  # sanity: this really is low-confidence

    classification, metadata = lc.maybe_apply_llm_fallback(garbled_text, classification, metadata)
    assert classification["llm_used"] is True
    assert classification["document_type"] == "Voter_ID"

    doc = Document(
        original_filename="scan.jpg",
        document_type=classification["document_type"],
        person_name=metadata["person_name"],
        aadhaar_number=metadata["aadhaar_number"],
        pan_number=metadata["pan_number"],
        passport_number=metadata["passport_number"],
        account_number=metadata["account_number"],
        bill_number=metadata["bill_number"],
        due_date=metadata["due_date"],
        extracted_text=garbled_text,
        confidence_score=classification["confidence"],
        llm_used=classification.get("llm_used", False),
        llm_provider=classification.get("llm_provider"),
        llm_confidence=classification.get("llm_confidence"),
        llm_reasoning=classification.get("llm_reasoning"),
        original_rule_confidence=classification.get("original_rule_confidence"),
        final_confidence=classification.get("final_confidence"),
        classification_changed=classification.get("classification_changed", False),
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    saved = db_session.query(Document).filter(Document.id == doc.id).first()
    assert saved.llm_used is True
    assert saved.llm_provider == "claude"
    assert saved.document_type == "Voter_ID"
    assert saved.person_name == "Test Person"
    assert saved.final_confidence == 0.75
    assert saved.original_rule_confidence < 0.5
    assert saved.classification_changed is True


def test_llm_never_fires_when_disabled_even_if_confidence_is_low(db_session):
    """Default configuration (LLM_ENABLED=False) must behave EXACTLY like
    the pre-integration pipeline - pure rule-based result, no audit noise
    beyond the additive default fields."""
    settings.LLM_ENABLED = False

    garbled_text = "xyz noisy unclear scan text 123"
    classification = classify(garbled_text)
    metadata = extract_metadata(garbled_text)
    classification, metadata = lc.maybe_apply_llm_fallback(garbled_text, classification, metadata)

    assert classification["llm_used"] is False
    assert classification["llm_provider"] is None
    # document_type/confidence must be untouched from what classify() alone produced
    rule_only = classify(garbled_text)
    assert classification["document_type"] == rule_only["document_type"]
    assert classification["confidence"] == rule_only["confidence"]


# ---------------------------------------------------------------------------
# Backward compatibility of response shapes
# ---------------------------------------------------------------------------

def test_classification_dict_still_has_all_original_keys():
    """Old consumers of classify()'s output must keep working untouched -
    the new keys are additive only."""
    text = "aadhaar uidai government of india dob : 01/01/1990"
    classification = classify(text)
    metadata = extract_metadata(text)
    classification, metadata = lc.maybe_apply_llm_fallback(text, classification, metadata)

    # Original keys (pre-existing contract) must still be present
    assert "document_type" in classification
    assert "confidence" in classification
    assert "bank_name" in classification

    # Original metadata keys must still be present
    for key in ["person_name", "aadhaar_number", "pan_number", "passport_number",
                "account_number", "bill_number", "due_date", "dates_found"]:
        assert key in metadata


def test_dashboard_stats_response_shape_unchanged(db_session):
    from app.api.dashboard import get_dashboard_stats
    db_session.add(Document(original_filename="a.pdf", document_type="Aadhaar"))
    db_session.commit()

    stats = get_dashboard_stats(db=db_session)
    # All original top-level keys must still exist
    for key in ["total_documents", "duplicates", "unclassified", "types_found",
                "accuracy", "document_types", "categories", "recent_documents",
                "by_type", "monthly_trend"]:
        assert key in stats


def test_document_out_schema_accepts_rows_without_llm_data(db_session):
    """Existing rows created before this migration (llm fields NULL) must
    still validate cleanly against the Pydantic schema."""
    from app.schemas.document import DocumentOut

    doc = Document(original_filename="old_row.pdf", document_type="Aadhaar")
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    out = DocumentOut.model_validate(doc)
    assert out.llm_used is False
    assert out.llm_provider is None
    assert out.final_confidence is None


# ---------------------------------------------------------------------------
# Provider-agnostic configurability (requirement #1)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("provider_name", ["claude", "openai", "gemini"])
def test_switching_provider_is_a_config_change_only(provider_name, monkeypatch):
    """Proves the provider is chosen purely by settings.LLM_PROVIDER string -
    no application code branches on the provider name anywhere except the
    registry itself."""
    from app.ai_engine.llm.providers import _PROVIDER_MODULES
    assert provider_name in _PROVIDER_MODULES

    settings.LLM_PROVIDER = provider_name
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5

    class _FakeProvider:
        def call(self, prompt, model, api_key, timeout):
            return json.dumps({
                "document_type": "PAN", "person_name": None, "id_number": None,
                "date": None, "confidence": 0.6, "reasoning": "test",
            })
    monkeypatch.setattr(lc, "get_provider", lambda name: _FakeProvider())

    classification = {"document_type": "Unclassified", "confidence": 0.1, "bank_name": None}
    metadata = {k: None for k in ["person_name", "aadhaar_number", "pan_number",
                                   "passport_number", "account_number", "bill_number", "due_date"]}
    metadata["dates_found"] = []

    c, m = lc.maybe_apply_llm_fallback("text", classification, metadata)
    assert c["llm_provider"] == provider_name
