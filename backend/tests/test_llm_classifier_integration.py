from unittest.mock import patch

import pytest

from app.ai_engine.llm.llm_classifier import classify_with_llm, maybe_apply_llm_fallback
from app.ai_engine.llm.request_manager import llm_request_manager
from app.config import settings


@pytest.fixture(autouse=True)
def _reset_settings():
    original = {
        "LLM_ENABLED": settings.LLM_ENABLED,
        "LLM_PROVIDER": settings.LLM_PROVIDER,
        "LLM_CONFIDENCE_THRESHOLD": settings.LLM_CONFIDENCE_THRESHOLD,
        "LLM_ALLOW_CONFIDENCE_DOWNGRADE": settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE,
    }
    yield
    for key, value in original.items():
        setattr(settings, key, value)


class TestBackwardCompatibility:
    def test_classify_with_llm_still_callable_with_just_text(self):
        """Existing call sites that only pass `text` (no document_id/job_id)
        must keep working exactly as before."""
        settings.LLM_ENABLED = False
        result = classify_with_llm("some ocr text")
        assert result is None  # LLM disabled -> unavailable, same as before

    def test_maybe_apply_llm_fallback_still_callable_with_three_positional_args(self):
        settings.LLM_ENABLED = False
        classification = {"document_type": "Unclassified", "confidence": 0.1}
        metadata = {}
        result_classification, result_metadata = maybe_apply_llm_fallback(
            "some text", classification, metadata
        )
        assert result_classification["llm_used"] is False
        assert result_metadata == {}

    def test_llm_disabled_returns_none_without_touching_manager(self):
        settings.LLM_ENABLED = False
        with patch.object(llm_request_manager, "submit") as mock_submit:
            result = classify_with_llm("text")
            assert result is None
            mock_submit.assert_not_called()

    def test_unknown_provider_returns_none_without_touching_manager(self):
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "not_a_real_provider"
        with patch.object(llm_request_manager, "submit") as mock_submit:
            result = classify_with_llm("text")
            assert result is None
            mock_submit.assert_not_called()


class TestRoutesThroughRequestManager:
    def test_successful_call_routes_through_manager_and_parses_json(self):
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "claude"

        fake_response = (
            '{"document_type": "Aadhaar", "person_name": "R KUMAR", '
            '"id_number": "123456789012", "date": "01/01/2024", '
            '"confidence": 0.92, "reasoning": "Matches Aadhaar format"}'
        )

        with patch.object(llm_request_manager, "submit", return_value=fake_response) as mock_submit:
            result = classify_with_llm("some ocr text", document_id=42, job_id=7)

        assert result is not None
        assert result["document_type"] == "Aadhaar"
        assert result["person_name"] == "R KUMAR"
        assert result["confidence"] == 0.92

        # Confirms document_id/job_id actually reach the manager for logging.
        _, kwargs = mock_submit.call_args
        assert kwargs["document_id"] == 42
        assert kwargs["job_id"] == 7
        assert kwargs["provider"] == "claude"

    def test_manager_exception_results_in_none_not_a_raised_exception(self):
        """The manager may exhaust retries and raise - classify_with_llm's
        existing contract is to swallow that and return None, exactly as
        it did when calling the provider directly."""
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "gemini"

        with patch.object(llm_request_manager, "submit", side_effect=RuntimeError("exhausted")):
            result = classify_with_llm("some text")

        assert result is None

    def test_maybe_apply_llm_fallback_passes_ids_through_to_classify_with_llm(self):
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "claude"
        settings.LLM_CONFIDENCE_THRESHOLD = 0.9  # force fallback to trigger

        fake_response = (
            '{"document_type": "PAN", "person_name": null, "id_number": null, '
            '"date": null, "confidence": 0.8, "reasoning": "test"}'
        )
        classification = {"document_type": "Unclassified", "confidence": 0.1}
        metadata = {}

        with patch.object(llm_request_manager, "submit", return_value=fake_response) as mock_submit:
            maybe_apply_llm_fallback(
                "some text", classification, metadata, document_id=99, job_id=3
            )

        _, kwargs = mock_submit.call_args
        assert kwargs["document_id"] == 99
        assert kwargs["job_id"] == 3


class TestConfidenceClampingPreserved:
    """These behaviors existed in the real llm_classifier.py before the
    request-manager integration - confirming the integration didn't
    regress them, since it touches classify_with_llm's call path."""

    def test_unclassified_result_clamped_to_zero_when_downgrade_allowed(self):
        """Isolates the Unclassified-clamp itself: with
        LLM_ALLOW_CONFIDENCE_DOWNGRADE=True, nothing else can mask it, so
        the effective confidence must show exactly 0.0 despite the
        provider reporting 1.0."""
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "gemini"
        settings.LLM_CONFIDENCE_THRESHOLD = 0.9
        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = True

        fake_response = (
            '{"document_type": "Unclassified", "person_name": null, "id_number": null, '
            '"date": null, "confidence": 1.0, "reasoning": "garbled text"}'
        )
        classification = {"document_type": "Unclassified", "confidence": 0.4}
        metadata = {}

        with patch.object(llm_request_manager, "submit", return_value=fake_response):
            result_classification, _ = maybe_apply_llm_fallback("garbled", classification, metadata)

        assert result_classification["confidence"] == 0.0
        assert result_classification["final_confidence"] == 0.0
        assert result_classification["llm_confidence"] == 1.0  # raw value preserved for audit

        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False  # reset for other tests

    def test_unclassified_result_with_default_no_downgrade_keeps_original_confidence(self):
        """With the default LLM_ALLOW_CONFIDENCE_DOWNGRADE=False, the
        Unclassified-clamp (forcing the LLM's contribution to 0) and the
        no-downgrade rule combine via max(original, 0) - so a document that
        already had some rule-based confidence keeps it, rather than being
        driven to 0 just because the LLM couldn't classify it either."""
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "gemini"
        settings.LLM_CONFIDENCE_THRESHOLD = 0.9
        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False

        fake_response = (
            '{"document_type": "Unclassified", "person_name": null, "id_number": null, '
            '"date": null, "confidence": 1.0, "reasoning": "garbled text"}'
        )
        classification = {"document_type": "Unclassified", "confidence": 0.4}
        metadata = {}

        with patch.object(llm_request_manager, "submit", return_value=fake_response):
            result_classification, _ = maybe_apply_llm_fallback("garbled", classification, metadata)

        assert result_classification["confidence"] == 0.4  # unchanged - max(0.4, 0) = 0.4
        assert result_classification["llm_confidence"] == 1.0  # raw value still preserved

    def test_confidence_downgrade_prevented_by_default(self):
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "gemini"
        settings.LLM_CONFIDENCE_THRESHOLD = 0.9
        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False

        # LLM reports LOWER confidence than the rule-based result already had.
        fake_response = (
            '{"document_type": "PAN", "person_name": null, "id_number": null, '
            '"date": null, "confidence": 0.3, "reasoning": "uncertain"}'
        )
        classification = {"document_type": "PAN", "confidence": 0.6}
        metadata = {}

        with patch.object(llm_request_manager, "submit", return_value=fake_response):
            result_classification, _ = maybe_apply_llm_fallback("text", classification, metadata)

        # Must not drop below the original rule-based 0.6.
        assert result_classification["confidence"] == 0.6
        assert result_classification["llm_confidence"] == 0.3  # raw value still preserved

        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False  # reset for other tests

    def test_confidence_downgrade_allowed_when_explicitly_enabled(self):
        settings.LLM_ENABLED = True
        settings.LLM_PROVIDER = "gemini"
        settings.LLM_CONFIDENCE_THRESHOLD = 0.9
        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = True

        fake_response = (
            '{"document_type": "PAN", "person_name": null, "id_number": null, '
            '"date": null, "confidence": 0.3, "reasoning": "uncertain"}'
        )
        classification = {"document_type": "PAN", "confidence": 0.6}
        metadata = {}

        with patch.object(llm_request_manager, "submit", return_value=fake_response):
            result_classification, _ = maybe_apply_llm_fallback("text", classification, metadata)

        assert result_classification["confidence"] == 0.3

        settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE = False  # reset for other tests
