"""
LLM Fallback Classifier
------------------------
Provider-agnostic LLM fallback for low-confidence documents. This module is
the ONLY place that decides whether to call an LLM and how to merge its
output back into the pipeline's classification/metadata dicts. Both call
sites (the OCR pipeline in ocr_service.py and the text-only rescan path in
rescan.py) go through the single `maybe_apply_llm_fallback()` entry point
below, so the gating rule and the merge rule can never drift apart between
the two pipelines.

Design rules (do not violate):
  - The LLM NEVER replaces OCR. It only ever sees text that OCR/PDF-extraction
    already produced.
  - The LLM NEVER replaces the rule-based classifier as the primary path. It
    is only consulted when the rule-based classification confidence is below
    settings.LLM_CONFIDENCE_THRESHOLD.
  - The LLM's output is never trusted blindly. `_validate_llm_output` and
    `_apply_typed_id_field` re-validate every field against the same
    constraints the rule-based system already enforces (known document
    types, known ID formats) before anything is written into `metadata` or
    `classification`.
  - No generic ID column is introduced. An LLM-extracted ID number is only
    kept if it can be routed into one of the EXISTING typed fields
    (aadhaar_number / pan_number / passport_number / account_number /
    bill_number), and only if it passes a format check and doesn't already
    have a rule-based value (rule-based NER always wins over the LLM when
    both found something).

Concurrency note (request manager):
  The actual provider HTTP call in `classify_with_llm()` is routed through
  `app.ai_engine.llm.request_manager.llm_request_manager`, which caps how
  many LLM calls are in flight at once (independent of OCR's own thread
  pool concurrency), retries transient failures (429/5xx/timeouts) with
  exponential backoff, and fails fast on auth/invalid-request errors. This
  replaces the previous direct `provider.call(...)` invocation, which had
  no concurrency limit of its own. The `except Exception` below remains as
  the final safety net that preserves this function's existing contract:
  any failure, of any kind, results in `None` ("LLM unavailable"), never an
  exception propagating to the caller.
"""
import json
import logging
import re
from typing import Optional

from app.config import settings
from app.ai_engine.classification.classifier import LABELS
from app.ai_engine.llm.providers import get_provider
from app.ai_engine.llm.request_manager import llm_request_manager

logger = logging.getLogger(__name__)


# Document types that have a natural home among the existing typed ID
# columns. Anything not in this map (Driving_License, Voter_ID, GST_Document,
# etc.) simply has no typed slot to put an ID into - the LLM's id_number is
# then dropped rather than forcing it somewhere that doesn't fit.
_TYPED_ID_FIELD_BY_DOCTYPE = {
    "Aadhaar": "aadhaar_number",
    "PAN": "pan_number",
    "Passport": "passport_number",
    "Bank_Statement": "account_number",
    "Electricity_Bill": "bill_number",
    "Water_Bill": "bill_number",
    "Gas_Bill": "bill_number",
    "Telecom_Bill": "bill_number",
}

_AADHAAR_DIGITS_RE = re.compile(r"^\d{12}$")
_PAN_FORMAT_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
_PASSPORT_FORMAT_RE = re.compile(r"^[A-Z][0-9]{7}$")
_DATE_RE = re.compile(r"^\d{1,2}[\/\-.]\d{1,2}[\/\-.]\d{2,4}$")

# Keep the prompt bounded regardless of how much OCR text came back - long
# receipts/statements can run to tens of thousands of characters and most
# LLMs don't need more than the first couple pages worth to classify.
_MAX_PROMPT_CHARS = 6000


def _build_prompt(text: str) -> str:
    doc_types = ", ".join(LABELS)
    snippet = text[:_MAX_PROMPT_CHARS]
    return f"""You are a document classification assistant for a personal document
organizer used in India. You will be given OCR-extracted text from a single
document. The OCR text may contain noise, missing characters, or garbled
words - do your best with what's there.

Classify the document and extract key fields.

Allowed document_type values (choose exactly one, or "Unclassified" if none
genuinely fit - do not force a bad match):
{doc_types}

Respond with ONLY a single JSON object - no prose, no markdown code fences -
with exactly these keys:
{{
  "document_type": "<one of the allowed values above, exactly as written>",
  "person_name": "<the document holder's/customer's full name, or null>",
  "id_number": "<any single ID, account, or bill number found, or null>",
  "date": "<a relevant date (issue date, due date, statement date) in DD/MM/YYYY or DD-MM-YYYY format, or null>",
  "confidence": <your confidence in this classification, a float between 0.0 and 1.0>,
  "reasoning": "<one brief sentence explaining your classification>"
}}

Document text:
---
{snippet}
---"""


def _strip_code_fences(raw: str) -> str:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _safe_parse_json(raw: str) -> Optional[dict]:
    """Never trust the LLM to return clean JSON. Strip fences, try a direct
    parse, then fall back to pulling out the first {...} block."""
    if not raw or not raw.strip():
        return None
    cleaned = _strip_code_fences(raw)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


# A document that ends up "Unclassified" - whether because the LLM itself
# said so, or because validation coerced a hallucinated/unrecognized label
# into it - can never let its OPERATIONAL confidence look high. Some
# providers (Gemini, observed in practice) report a high confidence value
# meaning "I'm sure this text is unclassifiable", which is a different thing
# entirely from "I'm sure of this classification". The raw number is still
# preserved in classification["llm_confidence"] for audit/debugging (see
# maybe_apply_llm_fallback below) - only the effective/final confidence used
# operationally treats an Unclassified result as carrying zero confidence.


def _validate_llm_output(raw_output: dict) -> dict:
    """Sanitize every field from the LLM's raw JSON. Nothing from here is
    written into the database or filesystem paths without passing through
    this function first."""
    document_type = raw_output.get("document_type")
    if not isinstance(document_type, str) or document_type not in LABELS:
        document_type = "Unclassified"

    person_name = raw_output.get("person_name")
    if not isinstance(person_name, str) or not person_name.strip():
        person_name = None
    else:
        person_name = person_name.strip()[:255]

    id_number = raw_output.get("id_number")
    if not isinstance(id_number, str) or not id_number.strip():
        id_number = None
    else:
        id_number = id_number.strip()[:100]

    date = raw_output.get("date")
    if not isinstance(date, str) or not _DATE_RE.match(date.strip()):
        date = None
    else:
        date = date.strip()

    try:
        confidence = float(raw_output.get("confidence"))
    except (TypeError, ValueError):
        confidence = 0.0
    confidence = max(0.0, min(1.0, confidence))

    reasoning = raw_output.get("reasoning")
    reasoning = reasoning.strip()[:1000] if isinstance(reasoning, str) else ""

    return {
        "document_type": document_type,
        "person_name": person_name,
        "id_number": id_number,
        "date": date,
        "confidence": confidence,
        "reasoning": reasoning,
    }


def _apply_typed_id_field(document_type: str, id_number: Optional[str], metadata: dict) -> None:
    """Route the LLM's generic id_number into an EXISTING typed field only.
    Never creates a new/generic column. Rule-based NER always wins if it
    already found a value for that field."""
    if not id_number:
        return

    field = _TYPED_ID_FIELD_BY_DOCTYPE.get(document_type)
    if not field:
        return  # no typed slot for this doc type -> intentionally dropped

    if metadata.get(field):
        return  # rule-based extractor already found one - don't overwrite it

    cleaned_digits = id_number.replace(" ", "").replace("-", "")
    upper = cleaned_digits.upper()

    if field == "aadhaar_number":
        if not _AADHAAR_DIGITS_RE.match(cleaned_digits):
            return
        metadata[field] = cleaned_digits
    elif field == "pan_number":
        if not _PAN_FORMAT_RE.match(upper):
            return
        metadata[field] = upper
    elif field == "passport_number":
        if not _PASSPORT_FORMAT_RE.match(upper):
            return
        metadata[field] = upper
    else:
        # account_number / bill_number have no fixed structural format in
        # this system's rule-based extractor either (see extractor.py's
        # ACCOUNT_RE / BILL_RE) - accept as-is once non-empty.
        metadata[field] = id_number.strip()


def classify_with_llm(
    text: str,
    *,
    document_id: Optional[int] = None,
    job_id: Optional[int] = None,
) -> Optional[dict]:
    """
    Calls the configured provider (routed through the request manager - see
    module docstring) and returns a validated dict, or None if the LLM is
    disabled, misconfigured, unreachable, or returns something unparseable.
    A None return means "treat as unavailable" - callers must keep the
    existing rule-based result rather than erroring out.

    `document_id`/`job_id` are optional and purely for structured
    logging/tracing inside the request manager - every existing call site
    that doesn't pass them continues to work unchanged.
    """
    if not settings.LLM_ENABLED:
        return None

    provider = get_provider(settings.LLM_PROVIDER)
    if provider is None:
        return None

    prompt = _build_prompt(text)
    try:
        raw_response = llm_request_manager.submit(
            lambda: provider.call(
                prompt=prompt,
                model=settings.LLM_MODEL,
                api_key=settings.LLM_API_KEY,
                timeout=settings.LLM_TIMEOUT_SECONDS,
            ),
            provider=settings.LLM_PROVIDER,
            model=settings.LLM_MODEL,
            document_id=document_id,
            job_id=job_id,
        )
    except Exception as exc:
        # Network error, auth error, rate limit exhausted after retries, SDK
        # not installed, etc. The request manager already logs every
        # individual attempt with full structured detail (retry_count,
        # failure_category, response_time, etc.) - this is just the final
        # safety net preserving this function's "never raises" contract.
        # The LLM is a fallback, not a required dependency - log it so it's
        # visible in production, but don't propagate: the caller keeps the
        # rule-based result rather than erroring out.
        logger.warning(
            "LLM provider '%s' call failed, falling back to rule-based result: %s",
            settings.LLM_PROVIDER, exc,
        )
        return None

    parsed = _safe_parse_json(raw_response)
    if parsed is None:
        logger.warning(
            "LLM provider '%s' returned unparseable output, falling back to rule-based result",
            settings.LLM_PROVIDER,
        )
        return None

    return _validate_llm_output(parsed)


def maybe_apply_llm_fallback(
    text: str,
    classification: dict,
    metadata: dict,
    *,
    document_id: Optional[int] = None,
    job_id: Optional[int] = None,
) -> tuple[dict, dict]:
    """
    The single shared gate + merge point used by every caller.

    Always returns (classification, metadata) enriched with audit fields,
    whether or not the LLM actually fired:
      - llm_used                 bool
      - llm_provider              str | None
      - llm_confidence            float | None
      - llm_reasoning             str | None
      - original_rule_confidence  float   (the rule-based confidence BEFORE any LLM call)
      - final_confidence          float   (the confidence actually used going forward)
      - classification_changed    bool    (True if the LLM changed document_type)

    Only calls the LLM when:
      - settings.LLM_ENABLED is True, AND
      - the rule-based confidence is below settings.LLM_CONFIDENCE_THRESHOLD, AND
      - there is actual text to classify.

    `document_id`/`job_id` are optional and purely for structured
    logging/tracing through to classify_with_llm(); every existing call
    site that doesn't pass them continues to work unchanged.
    """
    original_confidence = classification.get("confidence", 0.0)

    classification.setdefault("llm_used", False)
    classification.setdefault("llm_provider", None)
    classification.setdefault("llm_confidence", None)
    classification.setdefault("llm_reasoning", None)
    classification.setdefault("original_rule_confidence", original_confidence)
    classification.setdefault("final_confidence", original_confidence)
    classification.setdefault("classification_changed", False)

    if not settings.LLM_ENABLED:
        return classification, metadata
    if original_confidence >= settings.LLM_CONFIDENCE_THRESHOLD:
        return classification, metadata
    if not text or not text.strip():
        return classification, metadata

    llm_result = classify_with_llm(text, document_id=document_id, job_id=job_id)
    if llm_result is None:
        return classification, metadata  # LLM unavailable/failed -> keep rule-based result untouched

    original_doc_type = classification.get("document_type", "Unclassified")
    new_doc_type = llm_result["document_type"]
    changed = new_doc_type != original_doc_type

    # `llm_confidence` always reflects exactly what the LLM reported, for an
    # honest audit trail. `confidence`/`final_confidence` (the numbers that
    # actually get displayed/stored as the document's confidence) are only
    # allowed to drop below the pre-LLM rule-based score if
    # LLM_ALLOW_CONFIDENCE_DOWNGRADE is explicitly turned on - otherwise a
    # document can only look MORE confident after the fallback ran, never less.
    #
    # Separately: an "Unclassified" result must never look confident, no
    # matter what number the provider reports. Different LLMs interpret
    # "confidence in this classification" differently when the classification
    # itself is "I couldn't classify this" - observed in practice: Gemini
    # sometimes reports confidence=1.0 meaning "I'm sure this is
    # unclassifiable," which would otherwise make an unclassified document
    # look like a settled, trustworthy result and hide it from any
    # "needs review" / low-confidence filter elsewhere in the app.
    # llm_confidence keeps the raw number either way (useful for debugging
    # provider behavior); only the effective/displayed confidence is clamped.
    if new_doc_type == "Unclassified":
        llm_effective_confidence = 0.0
    else:
        llm_effective_confidence = llm_result["confidence"]

    if settings.LLM_ALLOW_CONFIDENCE_DOWNGRADE:
        effective_confidence = llm_effective_confidence
    else:
        effective_confidence = max(original_confidence, llm_effective_confidence)

    classification["document_type"] = new_doc_type
    classification["confidence"] = effective_confidence
    classification["final_confidence"] = effective_confidence
    classification["llm_used"] = True
    classification["llm_provider"] = settings.LLM_PROVIDER
    classification["llm_confidence"] = llm_result["confidence"]
    classification["llm_reasoning"] = llm_result["reasoning"]
    classification["original_rule_confidence"] = original_confidence
    classification["classification_changed"] = changed

    if llm_result["person_name"] and not metadata.get("person_name"):
        metadata["person_name"] = llm_result["person_name"]
    if llm_result["date"] and not metadata.get("due_date"):
        metadata["due_date"] = llm_result["date"]

    _apply_typed_id_field(new_doc_type, llm_result["id_number"], metadata)

    return classification, metadata
