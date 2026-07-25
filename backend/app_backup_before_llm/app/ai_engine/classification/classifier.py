"""
Document Classifier
--------------------
Hybrid approach:
  1. Rule-based keyword scoring (always on, fast, no dependencies)
  2. Optional semantic scoring via sentence-transformers (USE_SENTENCE_TRANSFORMERS=true)

The rule-based score and semantic score are combined; rule-based wins ties since
keyword matches on official document text (e.g. "UIDAI", "Permanent Account Number")
are highly reliable signals.
"""
from app.ai_engine.classification.keywords import DOCUMENT_KEYWORDS, detect_bank
from app.config import settings
import re
from app.ai_engine.classification.keywords import (
    DOCUMENT_KEYWORDS, NEGATIVE_KEYWORDS, CATEGORY_PRIORITY, REGEX_PATTERNS
)
# NOTE: a dead `from improved_classifier import (...)` block used to sit here.
# That module does not exist anywhere in this codebase, so the import failed
# at load time (verified) and broke every import of this file. None of the
# names it imported (KEYWORD_RULES, find_valid_aadhaar, extract_name,
# looks_like_non_document, classify) were referenced anywhere else in this
# file — the local `classify` defined below already shadowed the imported
# one — so the block was pure dead code. Removed.
# Strong structural ID patterns. A regex-format match (e.g. a valid PAN number
# shape) is a far more reliable signal than fragile keyword text, since these
# formats are very unlikely to appear by coincidence in unrelated documents.
_PAN_PATTERN = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
_AADHAAR_PATTERN = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")

_PAN_CARD_ANCHORS = re.compile(
    r"income tax department|permanent account number|govt\.? of india.{0,50}pan|"
    r"\bincome\s*tax\b.{0,30}\bcard\b",
    re.IGNORECASE,
)
_AADHAAR_CARD_ANCHORS = re.compile(
    r"uidai|unique identification authority|enrolment no|enrolment number|"
    r"\bvid\b|government of india.{0,50}aadhaar|aadhaar.{0,50}government of india",
    re.IGNORECASE,
)
_PAYSLIP_SIGNALS = re.compile(
    r"salary slip|gross earning|net pay|net salary|\buan\b|\besic\b|"
    r"designation|employee\s*id|emp\.?\s*code",
    re.IGNORECASE,
)

# Maps each REGEX_PATTERNS key to the real classification category it should
# boost. Not a straight 1:1 pass-through: IFSC is a feature of Bank_Statement
# (not its own folder), and GST is a feature of GST_Document/Invoice â€” both
# are absent from DOCUMENT_KEYWORDS as top-level keys, so a naive loop would
# silently create phantom labels that could win max() and produce a
# document_type with no real folder behind it.
_REGEX_LABEL_TO_CATEGORY = {
    "Passport":        "Passport",
    "Driving_License": "Driving_License",
    "IFSC":            "Bank_Statement",
    "GST":             "GST_Document",
}

# Confidence boost applied when a structural ID regex matches.
_REGEX_MATCH_BOOST = 0.45

# Compile every entry in REGEX_PATTERNS once at import time. PAN/Aadhaar are
# skipped here â€” they have hand-written equivalents above with extra proximity
# checks (_PAN_PATTERN / _AADHAAR_PATTERN + "aadha" guard).
_COMPILED_REGEX_PATTERNS = {
    label: re.compile(pattern) for label, pattern in REGEX_PATTERNS.items()
    if label in _REGEX_LABEL_TO_CATEGORY
}
# Bank names alone (e.g. matched from a landmark like "Opp. Indian Bank")
# are too weak a signal on their own â€” require statement-specific context
# or multiple independent bank-related hits before trusting Bank_Statement.
_BANK_STATEMENT_STRUCTURAL_KEYWORDS = {
    "statement of account", "account statement", "ifsc", "bank statement",
    "credit card statement", "previous balance", "minimum amount due",
    "total amount due", "current outstanding", "linked cards",
    "opening balance", "closing balance",
}
_COMMON_ENGLISH_WORDS = [
    "the", "and", "for", "with", "this", "that", "from", "your", "have",
    "are", "was", "were", "will", "date", "name", "number", "total",
    "amount", "account", "address", "payment", "please", "page", "you",
    "not", "all", "any", "has", "can", "our", "per", "due", "type",
]
_embedder = None
_label_embeddings = None

LABELS = list(DOCUMENT_KEYWORDS.keys()) + ["Unclassified"]


def _get_embedder():
    """Lazily load sentence-transformers only if enabled and installed."""
    global _embedder, _label_embeddings
    if _embedder is None and settings.USE_SENTENCE_TRANSFORMERS:
        try:
            from sentence_transformers import SentenceTransformer
            _embedder = SentenceTransformer("all-MiniLM-L6-v2")
            label_texts = [f"This is a {label.replace('_', ' ')} document" for label in LABELS]
            _label_embeddings = _embedder.encode(label_texts, normalize_embeddings=True)
        except ImportError:
            return None
    return _embedder


def _rule_based_scores(text: str) -> dict[str, float]:
    lowered = text.lower()
    scores: dict[str, float] = {}
    for label, keywords in DOCUMENT_KEYWORDS.items():
        # Negative keyword check â€” block entire category if a disqualifier is found
        if any(neg in lowered for neg in NEGATIVE_KEYWORDS.get(label, [])):
            scores[label] = 0.0
            continue
        hits = 0
        structural_hits = 0
        strong_hits = 0
        weak_hits = 0
        for kw in keywords:
            # Word-boundary match - prevents short keywords like "lic" from matching
            # inside unrelated words like "applications"
            prefix = r"\b" if kw[0].isalnum() else ""
            suffix = r"\b" if kw[-1].isalnum() else ""
            pattern = prefix + re.escape(kw) + suffix
            if re.search(pattern, lowered):
                if kw in _BANK_STATEMENT_STRUCTURAL_KEYWORDS:
                    structural_hits += 1
                # Short keywords (< 5 chars, e.g. "rac", "lic", "vid") are too
                # collision-prone in noisy/garbled OCR text to count on their
                # own - they can coincidentally appear inside random character
                # soup from blurry photos. They only count once a stronger
                # (longer, more specific) keyword has already matched.
                if len(kw) < 5:
                    weak_hits += 1
                else:
                    strong_hits += 1
        hits = strong_hits + (weak_hits if strong_hits > 0 else 0)
        # A bank-statement match needs either real statement context
        # (IFSC, opening/closing balance, etc.) or 2+ independent hits â€”
        # a single bare bank-name mention is too easily a landmark/address
        # reference (e.g. "Opp. Indian Bank") rather than the document itself.
        if label == "Bank_Statement" and structural_hits == 0 and hits < 2:
            hits = 0
        if hits:
            # Priority boost: scaled to 0.0â€“0.10 so it only breaks ties,
            # never overrides a genuinely stronger keyword match
            priority_boost = CATEGORY_PRIORITY.get(label, 0) / 1000.0
            scores[label] = min(1.0, (hits / 3) + priority_boost)
    return scores


def _semantic_scores(text: str) -> dict[str, float]:
    embedder = _get_embedder()
    if embedder is None or not text.strip():
        return {}
    import numpy as np
    doc_embedding = embedder.encode([text[:2000]], normalize_embeddings=True)[0]
    sims = np.dot(_label_embeddings, doc_embedding)
    return {label: float(sim) for label, sim in zip(LABELS, sims)}


def classify(text: str) -> dict:
    """
    Returns:
        {
            "document_type": "Aadhaar",
            "confidence": 0.87,
            "bank_name": "HDFC" | None   (only set for Bank_Statement)
        }
    """
    if not text or not text.strip():
        return {"document_type": "Unclassified", "confidence": 0.0, "bank_name": None}

    lowered_full_text = text.lower()
    rule_scores = _rule_based_scores(text)
    semantic_scores = _semantic_scores(text) if settings.USE_SENTENCE_TRANSFORMERS else {}

    combined: dict[str, float] = {}
    for label in LABELS:
        rule = rule_scores.get(label, 0.0)
        semantic = semantic_scores.get(label, 0.0)
        # Rule-based carries more weight â€” keyword matches on official docs are very reliable
        combined[label] = (rule * 0.7) + (semantic * 0.3)

    # Strong structural ID patterns override weak/garbled keyword text.
   
    if _PAN_PATTERN.search(text) and (_PAN_CARD_ANCHORS.search(text) or not _PAYSLIP_SIGNALS.search(text)):
        combined["PAN"] = max(combined.get("PAN", 0.0), 0.55)
    if _AADHAAR_PATTERN.search(text) and _AADHAAR_CARD_ANCHORS.search(text) and not _PAYSLIP_SIGNALS.search(text):
        combined["Aadhaar"] = max(combined.get("Aadhaar", 0.0), 0.55)
    if _PAYSLIP_SIGNALS.search(text) or "by salary" in text.lower():
        combined["Salary_Slip"] = max(combined.get("Salary_Slip", 0.0), 0.65)

    # Generic structural-ID boost for GST, Passport, Driving_License, IFSC.
    # Applied to the REAL category name via _REGEX_LABEL_TO_CATEGORY, not the
    # raw regex key, to avoid phantom labels.
    for regex_label, pattern in _COMPILED_REGEX_PATTERNS.items():
        if pattern.search(text):
            target_category = _REGEX_LABEL_TO_CATEGORY[regex_label]
            if regex_label == "GST" and rule_scores.get(target_category, 0.0) <= 0.0:
                # A bare GSTIN-format match is too weak on its own â€” it's the
                # issuer's tax ID printed on countless bills/invoices/receipts,
                # not proof the document itself is a GST registration/return.
                # Only trust the boost when a real GST_Document keyword also hit.
                continue
            combined[target_category] = max(combined.get(target_category, 0.0), _REGEX_MATCH_BOOST)

    best_label = max(combined, key=combined.get) if combined else "Unclassified"
    best_score = combined.get(best_label, 0.0)

    if best_score < 0.15:
        return {"document_type": "Unclassified", "confidence": round(best_score, 3), "bank_name": None}

    bank_name = detect_bank(text) if best_label == "Bank_Statement" else None

    return {
        "document_type": best_label,
        "confidence": round(min(best_score, 1.0), 3),
        "bank_name": bank_name,
    }
