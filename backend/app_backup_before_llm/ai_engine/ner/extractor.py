from typing import Optional
import re


NAME_RE = re.compile(
    r"(?:Name|Customer\s*Name|Account\s*Holder(?:\s*Name)?|"
    r"Cardholder|Card\s*Holder|Holder\s*Name)\s*[:\-]\s*"
    r"[^A-Z]{0,10}"  # skip up to 10 noise chars like Â» 7
    r"(?:(?:Mr|Mrs|Ms|Dr|Shri|Smt)\.?[ \t]+)?"
    r"([A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){1,3})",
    re.MULTILINE | re.IGNORECASE
)

NAME_CAPS_RE = re.compile(
    r"(?:Name|Customer\s*Name|Account\s*Holder(?:\s*Name)?)\s*[:\-]\s*"
    r"([A-Z]{2,}(?:[ \t]+[A-Z]{2,}){1,3})",
    re.MULTILINE
)

MR_NAME_RE = re.compile(
    r"(?:^|\n)\s*(?:Mr\.?|Mrs\.?|Ms\.?|Dr\.?)[ \t]+"
    r"([A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){1,3})",
    re.MULTILINE
)

MR_NAME_CAPS_RE = re.compile(
    r"(?:^|\n)\s*(?:Mr\.?|Mrs\.?|Ms\.?|Dr\.?)[ \t]+"
    r"([A-Z]{2,}(?:[ \t]+[A-Z]{2,}){1,3})",
    re.MULTILINE
)

AADHAAR_NAME_RE = re.compile(
    r"(?:\|\s*)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\s*"
    r"(?:P\s*D\s*)?(?:Unbs\s*hirer\s*)?[\/\|]\s*DOB",
    re.IGNORECASE
)

LOOSE_NAME_RE = re.compile(
    r"\bName\s*[:\-]\s*(?:(?:Mr|Mrs|Ms|Dr|Shri|Smt)\.?\s+)?"
    r"([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]*){1,3})",
    re.IGNORECASE
)

AADHAAR_RE = re.compile(r"\b(\d{4}[\s\-]?\d{4}[\s\-]?\d{4})\b")
PAN_RE = re.compile(r"\b([A-Z]{5}[0-9]{4}[A-Z])\b")
PASSPORT_RE = re.compile(r"\b([A-Z][0-9]{7})\b")
ACCOUNT_RE = re.compile(r"(?:Account\s*(?:No\.?|Number))\s*[:\-]?\s*(\d{9,18})", re.IGNORECASE)
BILL_RE = re.compile(r"\b(?:Bill|Invoice|Receipt)[ \t]*(?:No\.?|Number)[ \t]*[:\-]?[ \t]*([A-Z0-9\-/]{4,20})\b", re.IGNORECASE)
DUE_DATE_RE = re.compile(r"(?:Due\s*Date|Payment\s*Due|Pay\s*By)\s*[:\-]?\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})", re.IGNORECASE)

NAME_BLOCKLIST = {
    "professional", "summary", "account", "statement", "date", "branch",
    "address", "subject", "opening", "closing", "balance", "period",
    "customer", "holder", "number", "details", "transactions", "of",
    "the", "and", "for", "by", "issued", "authority", "licensing",
    "government", "india", "union", "validity", "vehicle", "category",
    "mr", "mrs", "ms", "dr", "shri", "smt", "kumari", "sir", "madam",
    "contact", "emergency", "badge", "pozhichalur", "chennai", "welcome",
    "savings", "current", "ifsc", "micr", "nominee", "currency",
    "acc", "a/c", "ac", "ltd", "pvt", "corp", "bank", "sbi", "hdfc",
    "icici", "axis", "kotak", "yes", "pnb", "bob", "canara",
}

def _title_case(name: str) -> str:
    return " ".join(w.capitalize() for w in name.strip().split())


def _clean_name(raw: str) -> Optional[str]:
    if not raw:
        return None
    parts = raw.strip().split()
    filtered = [p for p in parts if p.lower() not in NAME_BLOCKLIST and len(p) >= 1]
    if len(filtered) < 1:
        return None
    if any(len(p) > 20 for p in filtered):
        return None
    result = " ".join(filtered[:3])
    if result == result.upper():
        result = _title_case(result)
    return result


def extract_metadata(text: str) -> dict:
    result = {
        "person_name": None,
        "aadhaar_number": None,
        "pan_number": None,
        "passport_number": None,
        "account_number": None,
        "bill_number": None,
        "due_date": None,
        "dates_found": [],
    }

    # 1. Labeled "Name: Thilak" (mixed case)
    m = NAME_RE.search(text)
    if m:
        result["person_name"] = _clean_name(m.group(1))

    # 2. Labeled "Name: THILAK AVINASH" (all caps)
    if not result["person_name"]:
        m = NAME_CAPS_RE.search(text)
        if m:
            result["person_name"] = _clean_name(m.group(1))

    # 3. "Mr. Thilak Avinash" (mixed case)
    if not result["person_name"]:
        m = MR_NAME_RE.search(text)
        if m:
            result["person_name"] = _clean_name(m.group(1))

    # 4. "Mr. THILAK AVINASH" (all caps)
    if not result["person_name"]:
        m = MR_NAME_CAPS_RE.search(text)
        if m:
            result["person_name"] = _clean_name(m.group(1))

    # 5. Aadhaar card: name before DOB marker
    if not result["person_name"]:
        m = AADHAAR_NAME_RE.search(text)
        if m:
            result["person_name"] = _clean_name(m.group(1))

    # 6. Last resort: loose "Name : X"
    if not result["person_name"]:
        m = LOOSE_NAME_RE.search(text)
        if m:
            result["person_name"] = _clean_name(m.group(1))

    # Aadhaar number
    text_lower = text.lower()
    if any(w in text_lower for w in ["aadhaar", "aadhar", "uid"]):
        m = AADHAAR_LABELED_RE.search(text)
        if m:
            raw = m.group(1).replace(" ", "").replace("-", "")
            if len(raw) == 12:
                result["aadhaar_number"] = raw
    # PAN
    m = PAN_RE.search(text)
    if m:
        result["pan_number"] = m.group(1)

    # Passport
    m = PASSPORT_RE.search(text)
    if m:
        result["passport_number"] = m.group(1)

    # Account number
    m = ACCOUNT_RE.search(text)
    if m:
        result["account_number"] = m.group(1)

    # Bill number
    m = BILL_RE.search(text)
    if m:
        result["bill_number"] = m.group(1)

    # Due date
    m = DUE_DATE_RE.search(text)
    if m:
        result["due_date"] = m.group(1)

    # Dates for filename
    result["dates_found"] = re.findall(
        r"\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}", text
    )

    return result

AADHAAR_LABELED_RE = re.compile(
    r"aadha[ae]?r\s*(?:no\.?|number)?\s*[:\-]?\s*(\d{4}[\s\-]?\d{4}[\s\-]?\d{4})",
    re.IGNORECASE,
)
