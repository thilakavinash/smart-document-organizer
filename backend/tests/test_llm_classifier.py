"""
Unit tests for app.ai_engine.llm.llm_classifier

These test the LLM fallback module in isolation, with the provider layer
mocked out (no real network calls, no API keys required to run these).

Run with:  pytest tests/test_llm_classifier.py -v
"""
import json
import pytest

from app.config import settings
from app.ai_engine.llm import llm_classifier as lc


def _base_classification(document_type="Unclassified", confidence=0.1):
    return {"document_type": document_type, "confidence": confidence, "bank_name": None}


def _base_metadata():
    return {
        "person_name": None, "aadhaar_number": None, "pan_number": None,
        "passport_number": None, "account_number": None, "bill_number": None,
        "due_date": None, "dates_found": [],
    }


class _FakeProvider:
    """A stand-in provider whose .call() returns a fixed JSON string."""
    def __init__(self, response_text):
        self._response_text = response_text

    def call(self, prompt, model, api_key, timeout):
        return self._response_text


@pytest.fixture(autouse=True)
def _reset_settings_and_provider(monkeypatch):
    """Ensure each test starts from clean, known settings and restores the
    real get_provider afterwards so tests don't leak into each other."""
    original_get_provider = lc.get_provider
    yield
    lc.get_provider = original_get_provider
    settings.LLM_ENABLED = False
    settings.LLM_PROVIDER = "claude"
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False


# ---------------------------------------------------------------------------
# Gating behavior
# ---------------------------------------------------------------------------

def test_llm_disabled_is_pure_passthrough():
    settings.LLM_ENABLED = False
    classification = _base_classification()
    metadata = _base_metadata()

    c, m = lc.maybe_apply_llm_fallback("some ocr text", dict(classification), dict(metadata))

    assert c["llm_used"] is False
    assert c["document_type"] == "Unclassified"
    assert c["final_confidence"] == 0.1
    assert c["original_rule_confidence"] == 0.1


def test_high_confidence_never_calls_provider():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5

    def _should_not_be_called(name):
        raise AssertionError("get_provider should not be called when confidence is already high")
    lc.get_provider = _should_not_be_called

    classification = _base_classification(document_type="Aadhaar", confidence=0.9)
    metadata = _base_metadata()

    c, m = lc.maybe_apply_llm_fallback("text", dict(classification), dict(metadata))

    assert c["llm_used"] is False
    assert c["document_type"] == "Aadhaar"
    assert c["final_confidence"] == 0.9


def test_empty_text_never_calls_provider():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.9  # force "would fire" on confidence alone

    def _should_not_be_called(name):
        raise AssertionError("get_provider should not be called on empty text")
    lc.get_provider = _should_not_be_called

    classification = _base_classification(confidence=0.1)
    metadata = _base_metadata()

    c, m = lc.maybe_apply_llm_fallback("   ", dict(classification), dict(metadata))
    assert c["llm_used"] is False


# ---------------------------------------------------------------------------
# Successful fallback + merge behavior
# ---------------------------------------------------------------------------

def test_llm_fallback_fires_and_merges_fields():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_PROVIDER = "claude"

    response = json.dumps({
        "document_type": "Aadhaar",
        "person_name": "Ravi Kumar",
        "id_number": "234567890123",
        "date": "15/03/2024",
        "confidence": 0.82,
        "reasoning": "Contains UIDAI and Aadhaar formatting.",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    classification = _base_classification(confidence=0.12)
    metadata = _base_metadata()

    c, m = lc.maybe_apply_llm_fallback("garbled aadhaar text", dict(classification), dict(metadata))

    assert c["llm_used"] is True
    assert c["llm_provider"] == "claude"
    assert c["document_type"] == "Aadhaar"
    assert c["classification_changed"] is True
    assert c["final_confidence"] == 0.82
    assert c["original_rule_confidence"] == 0.12
    assert m["aadhaar_number"] == "234567890123"
    assert m["person_name"] == "Ravi Kumar"
    assert m["due_date"] == "15/03/2024"


def test_classification_changed_is_false_when_llm_agrees_with_rules():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.9  # force fallback even on a doc that already agrees

    response = json.dumps({
        "document_type": "PAN",
        "person_name": None,
        "id_number": None,
        "date": None,
        "confidence": 0.6,
        "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    classification = _base_classification(document_type="PAN", confidence=0.55)
    metadata = _base_metadata()

    c, m = lc.maybe_apply_llm_fallback("text", dict(classification), dict(metadata))
    assert c["llm_used"] is True
    assert c["classification_changed"] is False


# ---------------------------------------------------------------------------
# Typed ID field routing (no generic id_number column)
# ---------------------------------------------------------------------------

def test_valid_id_routes_to_correct_typed_field():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "PAN", "person_name": None, "id_number": "ABCDE1234F",
        "date": None, "confidence": 0.7, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert m["pan_number"] == "ABCDE1234F"
    assert m["aadhaar_number"] is None


def test_malformed_id_is_rejected_even_with_matching_doc_type():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Aadhaar", "person_name": None, "id_number": "NOT-A-VALID-AADHAAR",
        "date": None, "confidence": 0.6, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert m["aadhaar_number"] is None


def test_doctype_with_no_typed_slot_drops_id_number():
    """Driving_License/Voter_ID/etc have no typed ID column - the id_number
    must be dropped, never forced into an unrelated field, and no generic
    column should exist to catch it."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Driving_License", "person_name": "Some Person",
        "id_number": "DL1420110012345", "date": None, "confidence": 0.7, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert all(m[f] is None for f in
               ["aadhaar_number", "pan_number", "passport_number", "account_number", "bill_number"])
    assert not hasattr(m, "llm_id_number")
    assert "id_number" not in m


def test_rule_based_value_is_never_overwritten_by_llm():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Aadhaar", "person_name": "LLM Name",
        "id_number": "234567890123", "date": None, "confidence": 0.8, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    metadata = _base_metadata()
    metadata["aadhaar_number"] = "111122223333"  # already found by rule-based NER

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), metadata)
    assert m["aadhaar_number"] == "111122223333"  # unchanged


# ---------------------------------------------------------------------------
# Resilience: the LLM is a fallback, not a hard dependency
# ---------------------------------------------------------------------------

def test_provider_exception_is_swallowed():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5

    class _CrashingProvider:
        def call(self, prompt, model, api_key, timeout):
            raise ConnectionError("simulated network failure")
    lc.get_provider = lambda name: _CrashingProvider()

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["llm_used"] is False
    assert c["document_type"] == "Unclassified"


def test_unparseable_llm_output_is_swallowed():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    lc.get_provider = lambda name: _FakeProvider("Sure! It's definitely an Aadhaar card, trust me.")

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["llm_used"] is False


def test_markdown_fenced_json_is_parsed():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    fenced = "```json\n" + json.dumps({
        "document_type": "PAN", "person_name": None, "id_number": "ABCDE1234F",
        "date": None, "confidence": 0.7, "reasoning": "PAN format matched",
    }) + "\n```"
    lc.get_provider = lambda name: _FakeProvider(fenced)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["llm_used"] is True
    assert c["document_type"] == "PAN"
    assert m["pan_number"] == "ABCDE1234F"


def test_unknown_provider_name_is_graceful_noop():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_PROVIDER = "totally_unknown_llm"
    # deliberately NOT monkeypatching get_provider - exercising the real registry

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["llm_used"] is False


def test_hallucinated_document_type_is_forced_to_unclassified():
    """If the LLM invents a label that isn't in the real LABELS list, it must
    not be trusted verbatim."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Some_Made_Up_Category", "person_name": None, "id_number": None,
        "date": None, "confidence": 0.9, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["document_type"] == "Unclassified"


def test_out_of_range_confidence_is_clamped():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "PAN", "person_name": None, "id_number": None,
        "date": None, "confidence": 5.0, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["final_confidence"] == 1.0


def test_malformed_date_is_rejected():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "PAN", "person_name": None, "id_number": None,
        "date": "not-a-date", "confidence": 0.7, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert m["due_date"] is None


# ---------------------------------------------------------------------------
# Provider registry
# ---------------------------------------------------------------------------

def test_provider_registry_lists_all_three():
    from app.ai_engine.llm.providers import available_providers
    assert set(available_providers()) == {"claude", "openai", "gemini"}


def test_provider_registry_unknown_name_returns_none():
    from app.ai_engine.llm.providers import get_provider as real_get_provider
    assert real_get_provider("nonexistent") is None
    assert real_get_provider("") is None
    assert real_get_provider(None) is None


# ---------------------------------------------------------------------------
# Confidence downgrade guard
# ---------------------------------------------------------------------------

def test_llm_lower_confidence_does_not_downgrade_by_default():
    """Default (LLM_ALLOW_CONFIDENCE_DOWNGRADE=False): the displayed
    confidence can only go up after the LLM fallback runs, never down -
    but llm_confidence itself must still report the LLM's true number."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False

    response = json.dumps({
        "document_type": "Voter_ID", "person_name": None, "id_number": None,
        "date": None, "confidence": 0.30, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    classification = _base_classification(document_type="Unclassified", confidence=0.45)
    c, m = lc.maybe_apply_llm_fallback("text", classification, _base_metadata())

    assert c["llm_confidence"] == 0.30          # raw LLM number, unaltered
    assert c["final_confidence"] == 0.45        # did NOT drop below pre-LLM score
    assert c["confidence"] == 0.45
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False  # restore default


def test_llm_lower_confidence_downgrades_when_explicitly_allowed():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = True

    response = json.dumps({
        "document_type": "Voter_ID", "person_name": None, "id_number": None,
        "date": None, "confidence": 0.30, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    classification = _base_classification(document_type="Unclassified", confidence=0.45)
    c, m = lc.maybe_apply_llm_fallback("text", classification, _base_metadata())

    assert c["llm_confidence"] == 0.30
    assert c["final_confidence"] == 0.30  # explicitly opted in to trusting the LLM outright
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False  # restore default


# ---------------------------------------------------------------------------
# PAN/passport internal-space tolerance
# ---------------------------------------------------------------------------

def test_pan_with_internal_space_is_accepted():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "PAN", "person_name": None, "id_number": "ABCDE 1234F",
        "date": None, "confidence": 0.7, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert m["pan_number"] == "ABCDE1234F"


def test_passport_with_internal_space_is_accepted():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Passport", "person_name": None, "id_number": "M 1234567",
        "date": None, "confidence": 0.7, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert m["passport_number"] == "M1234567"


# ---------------------------------------------------------------------------
# Unclassified confidence cap (regression test - found via real Gemini usage:
# Gemini reported confidence=1.0 meaning "I'm 100% sure this is garbled and
# unclassifiable", which must never be stored as if it meant "confident
# classification" - a maximally-confident Unclassified result would look
# resolved in a dashboard and could suppress future rescans)
# ---------------------------------------------------------------------------

def test_genuine_llm_unclassified_high_confidence_is_capped():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Unclassified", "person_name": None, "id_number": None,
        "date": None, "confidence": 1.0,
        "reasoning": "The document text is entirely garbled and contains no identifiable information.",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("garbled ocr noise", _base_classification(confidence=0.1), _base_metadata())
    assert c["document_type"] == "Unclassified"
    assert c["llm_confidence"] == 1.0  # raw provider number preserved for audit
    assert c["final_confidence"] <= 0.1  # but operational confidence never inflated


def test_hallucinated_doctype_coerced_to_unclassified_also_gets_capped():
    """Same cap must apply when a hallucinated/unknown label gets coerced to
    Unclassified by validation, not just when the LLM says Unclassified directly."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    response = json.dumps({
        "document_type": "Some_Made_Up_Category", "person_name": None, "id_number": None,
        "date": None, "confidence": 0.95, "reasoning": "test",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.1), _base_metadata())
    assert c["document_type"] == "Unclassified"
    assert c["llm_confidence"] == 0.95  # raw preserved even though the label was rejected
    assert c["final_confidence"] <= 0.1


# ---------------------------------------------------------------------------
# Unclassified must never look confident (regression: observed with real
# Gemini traffic reporting confidence=1.0 for documents it explicitly
# describes as unclassifiable/garbled in its own reasoning text)
# ---------------------------------------------------------------------------

def test_unclassified_result_never_shows_high_confidence():
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False

    response = json.dumps({
        "document_type": "Unclassified",
        "person_name": None,
        "id_number": None,
        "date": None,
        "confidence": 1.0,  # exactly what was observed in production
        "reasoning": "The document text is entirely garbled and contains no identifiable information.",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    classification = _base_classification(document_type="Unclassified", confidence=0.05)
    c, m = lc.maybe_apply_llm_fallback("garbled ocr noise", classification, _base_metadata())

    assert c["document_type"] == "Unclassified"
    assert c["final_confidence"] == 0.05  # stayed at the pre-LLM rule confidence, NOT inflated to 1.0
    assert c["confidence"] == 0.05
    assert c["llm_confidence"] == 1.0  # raw provider number preserved for audit/debugging
    assert c["llm_used"] is True
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False


def test_unclassified_with_downgrade_allowed_still_does_not_show_high_confidence():
    """Even with LLM_ALLOW_CONFIDENCE_DOWNGRADE=True (trust the LLM's number
    outright), Unclassified must still be clamped to 0 - that setting only
    governs whether a REAL classification's confidence can go down, not
    whether Unclassified can be dressed up as confident."""
    settings.LLM_ENABLED = True
    settings.LLM_CONFIDENCE_THRESHOLD = 0.5
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = True

    response = json.dumps({
        "document_type": "Unclassified", "person_name": None, "id_number": None,
        "date": None, "confidence": 1.0, "reasoning": "garbled",
    })
    lc.get_provider = lambda name: _FakeProvider(response)

    c, m = lc.maybe_apply_llm_fallback("text", _base_classification(confidence=0.05), _base_metadata())
    assert c["final_confidence"] == 0.0
    assert c["llm_confidence"] == 1.0
    settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False
