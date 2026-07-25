"""
tests/test_ocr_vision_fallback.py

Integration tests for the Vision LLM fallback trigger in
extract_with_fallback(). Mocks the OCR layer and the vision provider call
so trigger logic can be verified without real files, real OCR, or a real
provider request.

Note: classify / extract_metadata / maybe_apply_llm_fallback are imported
LOCALLY inside extract_with_fallback() (not at module level in
ocr_service.py), so they must be patched at their import source, not via
patch.object(ocr_service, ...).

Audit model under test (final production design):
  - Vision never invents a confidence value. _call_vision_provider()
    returns {"text": ..., "source": "vision"} - no "confidence" key.
  - A successful Vision adoption preserves the ORIGINAL OCR confidence on
    ocr_result["confidence"] - Vision changes the TEXT, not how well OCR
    read the pixels.
  - ocr_result["source"] == "vision" marks that the final text came from
    Vision rather than Tesseract/EasyOCR.
  - classification["llm_vision_used"] is True only when Vision's text was
    actually adopted (i.e. classify(vision_text) beat the current
    classification confidence); False on every other path, including when
    Vision ran but its result was rejected or empty.
"""
from unittest.mock import patch
import app.ai_engine.ocr.ocr_service as ocr_service


def _fake_ocr_result(text: str, confidence: float, images=None):
    return {
        "text": text,
        "confidence": confidence,
        "rendered_images": images if images is not None else ["fake_image"],
    }


def test_vision_fallback_not_triggered_on_short_but_readable_document():
    """Test A: high OCR confidence (0.95) + short text (~12 words) ->
    Vision must NOT execute; OCR result is returned as-is; llm_vision_used
    is False since Vision never ran."""
    short_readable_text = " ".join(["word"] * 12)
    fake_result = _fake_ocr_result(short_readable_text, confidence=0.95)

    with patch("app.ai_engine.classification.classifier.classify") as mock_classify, \
         patch("app.ai_engine.ner.extractor.extract_metadata", return_value={}), \
         patch("app.ai_engine.llm.llm_classifier.maybe_apply_llm_fallback") as mock_llm_fallback, \
         patch.object(ocr_service, "extract_text", return_value=fake_result), \
         patch.object(ocr_service, "_run_vision_fallback") as mock_vision:

        mock_classify.return_value = {"document_type": "Receipt", "confidence": 0.9}
        mock_llm_fallback.return_value = (
            {"document_type": "Receipt", "confidence": 0.9}, {}
        )

        result = ocr_service.extract_with_fallback("fake_path.jpg")

        mock_vision.assert_not_called()
        assert result["ocr_result"]["text"] == short_readable_text
        assert result["ocr_result"]["confidence"] == 0.95
        assert "source" not in result["ocr_result"] or result["ocr_result"].get("source") != "vision"
        assert result["classification"]["llm_vision_used"] is False


def test_vision_fallback_adopted_on_catastrophic_ocr_failure():
    """Test B: low OCR confidence (0.20) + very short text (~5 words) ->
    Vision executes exactly once. Its rule-based classification (0.85)
    beats the current one (0.1), so it is adopted:
      - ocr_result["source"] == "vision"
      - ocr_result["confidence"] preserves the ORIGINAL OCR confidence (0.20),
        never a fabricated Vision confidence
      - classification["llm_vision_used"] is True
    No assertion anywhere expects a fixed 0.9 (or any other invented)
    Vision confidence value."""
    unreadable_text = " ".join(["x"] * 5)
    fake_ocr_result = _fake_ocr_result(unreadable_text, confidence=0.20)
    # _call_vision_provider's real contract: no "confidence" key at all.
    fake_vision_result = {"text": "clear vision extracted text here", "source": "vision"}

    with patch("app.ai_engine.classification.classifier.classify") as mock_classify, \
         patch("app.ai_engine.ner.extractor.extract_metadata", return_value={"field": "value"}) as mock_extract_metadata, \
         patch("app.ai_engine.llm.llm_classifier.maybe_apply_llm_fallback") as mock_llm_fallback, \
         patch.object(ocr_service, "extract_text", return_value=fake_ocr_result), \
         patch.object(ocr_service, "_run_vision_fallback", return_value=fake_vision_result) as mock_vision, \
         patch.object(ocr_service.settings, "LLM_VISION_ENABLED", True), \
         patch.object(ocr_service.settings, "LLM_VISION_OCR_CONFIDENCE_THRESHOLD", 0.35), \
         patch.object(ocr_service.settings, "LLM_VISION_MIN_TEXT_LENGTH", 20):

        # Rule-based classification stays low-confidence on both the eng
        # and multilingual-retry passes (extract_text is mocked to always
        # return the same low-confidence OCR result, so needs_fallback
        # fires and classify() is called a second time for the
        # multilingual retry before Vision ever runs). Vision's
        # rule-based-classification-of-its-text (0.85) should win as the
        # final classification - not any confidence attributed to Vision
        # itself.
        mock_classify.side_effect = [
            {"document_type": "Unclassified", "confidence": 0.1},  # classification_eng
            {"document_type": "Unclassified", "confidence": 0.1},  # classification_multi
            {"document_type": "Receipt", "confidence": 0.85},      # classify(vision_text)
        ]
        mock_llm_fallback.return_value = (
            {"document_type": "Unclassified", "confidence": 0.1}, {"field": "value"}
        )

        result = ocr_service.extract_with_fallback("fake_path.jpg")

        mock_vision.assert_called_once()

        # Classification adopted from Vision's rule-based-classified text.
        assert result["classification"]["confidence"] == 0.85
        assert result["classification"]["llm_vision_used"] is True

        # Text adopted from Vision.
        assert result["ocr_result"]["text"] == "clear vision extracted text here"

        # Source marks this text as Vision-derived.
        assert result["ocr_result"]["source"] == "vision"

        # Original OCR confidence (0.20) is PRESERVED - not replaced with
        # any Vision-invented number (e.g. NOT 0.9).
        assert result["ocr_result"]["confidence"] == 0.20
        assert result["ocr_result"]["confidence"] != 0.9

        # metadata re-extracted from the adopted Vision text.
        mock_extract_metadata.assert_any_call("clear vision extracted text here")


def test_vision_fallback_skipped_when_disabled():
    """Vision must not execute when LLM_VISION_ENABLED is False, even if
    OCR confidence and text length both qualify. llm_vision_used stays
    False since Vision never ran."""
    fake_ocr_result = _fake_ocr_result("x x x", confidence=0.1)

    with patch("app.ai_engine.classification.classifier.classify",
               return_value={"document_type": "Unclassified", "confidence": 0.1}), \
         patch("app.ai_engine.ner.extractor.extract_metadata", return_value={}), \
         patch("app.ai_engine.llm.llm_classifier.maybe_apply_llm_fallback",
               return_value=({"document_type": "Unclassified", "confidence": 0.1}, {})), \
         patch.object(ocr_service, "extract_text", return_value=fake_ocr_result), \
         patch.object(ocr_service, "_run_vision_fallback") as mock_vision, \
         patch.object(ocr_service.settings, "LLM_VISION_ENABLED", False):

        result = ocr_service.extract_with_fallback("fake_path.jpg")

        mock_vision.assert_not_called()
        assert result["classification"]["llm_vision_used"] is False


def test_vision_fallback_rejected_when_worse_than_current_classification():
    """Vision runs (OCR confidence/length qualify) and DOES return text,
    but classify(vision_text) produces a LOWER confidence than the current
    classification. Vision's result must be rejected: the original OCR
    result and classification are left unchanged, and llm_vision_used stays
    False - adoption only happens when Vision's rule-based classification
    genuinely beats the current one, never unconditionally."""
    unreadable_text = " ".join(["x"] * 5)
    fake_ocr_result = _fake_ocr_result(unreadable_text, confidence=0.20)
    fake_vision_result = {"text": "vision text but classifies worse", "source": "vision"}

    with patch("app.ai_engine.classification.classifier.classify") as mock_classify, \
         patch("app.ai_engine.ner.extractor.extract_metadata", return_value={"field": "value"}) as mock_extract_metadata, \
         patch("app.ai_engine.llm.llm_classifier.maybe_apply_llm_fallback") as mock_llm_fallback, \
         patch.object(ocr_service, "extract_text", return_value=fake_ocr_result), \
         patch.object(ocr_service, "_run_vision_fallback", return_value=fake_vision_result) as mock_vision, \
         patch.object(ocr_service.settings, "LLM_VISION_ENABLED", True), \
         patch.object(ocr_service.settings, "LLM_VISION_OCR_CONFIDENCE_THRESHOLD", 0.35), \
         patch.object(ocr_service.settings, "LLM_VISION_MIN_TEXT_LENGTH", 20):

        # Text-LLM fallback pushes the rule-based confidence up to 0.7 -
        # HIGHER than what Vision's own text will classify at (0.3) below.
        mock_classify.side_effect = [
            {"document_type": "Unclassified", "confidence": 0.1},  # classification_eng
            {"document_type": "Unclassified", "confidence": 0.1},  # classification_multi
            {"document_type": "Receipt", "confidence": 0.3},       # classify(vision_text) - WORSE
        ]
        mock_llm_fallback.return_value = (
            {"document_type": "Bank_Statement", "confidence": 0.7}, {"field": "value"}
        )

        result = ocr_service.extract_with_fallback("fake_path.jpg")

        mock_vision.assert_called_once()  # Vision still runs - trigger is OCR-based, not classification-based

        # Vision's WORSE classification must be rejected - original
        # (post text-LLM-fallback) classification is preserved untouched.
        assert result["classification"]["confidence"] == 0.7
        assert result["classification"]["document_type"] == "Bank_Statement"
        assert result["classification"]["llm_vision_used"] is False

        # Original OCR text/result untouched - Vision's text never adopted.
        assert result["ocr_result"]["text"] == unreadable_text
        assert result["ocr_result"]["confidence"] == 0.20
        assert result["ocr_result"].get("source") != "vision"


def test_vision_fallback_empty_response_leaves_result_unchanged():
    """Vision runs but the provider returns no usable text (e.g. disabled
    mid-call, provider failure already absorbed by _call_vision_provider's
    own try/except, or a genuinely blank response). The original OCR
    result and classification must be left completely unchanged, and
    llm_vision_used stays False."""
    fake_ocr_result = _fake_ocr_result("x x x", confidence=0.1)
    empty_vision_result = {"text": "", "source": "vision"}

    with patch("app.ai_engine.classification.classifier.classify") as mock_classify, \
         patch("app.ai_engine.ner.extractor.extract_metadata", return_value={}) as mock_extract_metadata, \
         patch("app.ai_engine.llm.llm_classifier.maybe_apply_llm_fallback") as mock_llm_fallback, \
         patch.object(ocr_service, "extract_text", return_value=fake_ocr_result), \
         patch.object(ocr_service, "_run_vision_fallback", return_value=empty_vision_result) as mock_vision, \
         patch.object(ocr_service.settings, "LLM_VISION_ENABLED", True), \
         patch.object(ocr_service.settings, "LLM_VISION_OCR_CONFIDENCE_THRESHOLD", 0.35), \
         patch.object(ocr_service.settings, "LLM_VISION_MIN_TEXT_LENGTH", 20):

        mock_classify.side_effect = [
            {"document_type": "Unclassified", "confidence": 0.1},  # classification_eng
            {"document_type": "Unclassified", "confidence": 0.1},  # classification_multi
        ]
        mock_llm_fallback.return_value = (
            {"document_type": "Unclassified", "confidence": 0.1}, {}
        )

        result = ocr_service.extract_with_fallback("fake_path.jpg")

        mock_vision.assert_called_once()

        # classify() must NOT be called a 3rd time - empty vision text means
        # there's nothing to classify.
        assert mock_classify.call_count == 2

        # extract_metadata is called for BOTH the eng pass and the
        # multilingual retry pass (needs_fallback fires here, same as
        # classify() above) - 2 calls total BEFORE vision ever runs.
        # Vision's empty text must not trigger a 3rd (vision) call.
        assert mock_extract_metadata.call_count == 2

        assert result["classification"]["confidence"] == 0.1
        assert result["classification"]["llm_vision_used"] is False
        assert result["ocr_result"]["text"] == "x x x"
        assert result["ocr_result"]["confidence"] == 0.1
        assert result["ocr_result"].get("source") != "vision"


def test_vision_fallback_does_not_reraster_when_images_cached():
    """_run_vision_fallback must reuse cached rendered_images and never
    call the last-resort rasterizer when images are already present."""
    cached_images = ["already_rendered_page_1", "already_rendered_page_2"]
    ocr_result = {"text": "x", "confidence": 0.1, "rendered_images": cached_images}

    with patch.object(ocr_service, "_rasterize_pdf_pages") as mock_rasterize, \
         patch.object(ocr_service, "_call_vision_provider",
                      return_value={"text": "ok", "source": "vision"}) as mock_call:

        ocr_service._run_vision_fallback("fake_path.pdf", ocr_result)

        mock_rasterize.assert_not_called()
        mock_call.assert_called_once_with(cached_images, lang="eng")


def test_vision_fallback_rerasterizes_only_when_no_cached_images():
    """When rendered_images is empty/absent, the PDF is re-rasterized as a
    last resort (render-only, no OCR) before calling the provider."""
    ocr_result = {"text": "x", "confidence": 0.1, "rendered_images": []}

    with patch.object(ocr_service, "_rasterize_pdf_pages", return_value=["freshly_rendered"]) as mock_rasterize, \
         patch.object(ocr_service, "_call_vision_provider",
                      return_value={"text": "ok", "source": "vision"}) as mock_call:

        ocr_service._run_vision_fallback("fake_path.pdf", ocr_result)

        mock_rasterize.assert_called_once()
        mock_call.assert_called_once_with(["freshly_rendered"], lang="eng")


def test_call_vision_provider_never_returns_confidence_key():
    """Direct unit check on _call_vision_provider()'s contract: the
    returned dict must never contain a 'confidence' key - confirming no
    code path re-introduces a fabricated confidence value at the source."""
    with patch.object(ocr_service.settings, "LLM_VISION_ENABLED", False):
        result = ocr_service._call_vision_provider(["fake_image"])
        assert "confidence" not in result
        assert result == {"text": "", "source": "vision"}