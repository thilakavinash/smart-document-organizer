"""Patch script: fixes Aadhaar misclassification + name/number extraction bugs."""
import re
from pathlib import Path

CLASSIFIER = Path("app/ai_engine/classification/classifier.py")
EXTRACTOR = Path("app/ai_engine/ner/extractor.py")

def patch_classifier():
    text = CLASSIFIER.read_text(encoding="utf-8")

    old = '''if _AADHAAR_PATTERN.search(text) and "aadha" in text.lower():
        combined["Aadhaar"] = max(combined.get("Aadhaar", 0.0), 0.55)'''

    new = '''_AADHAAR_CARD_ANCHORS = re.compile(
        r"uidai|unique identification authority|enrolment no|enrolment number|"
        r"\\bvid\\b|government of india.{0,50}aadhaar|aadhaar.{0,50}government of india",
        re.IGNORECASE,
    )
    _PAYSLIP_SIGNALS = re.compile(
        r"salary slip|gross earning|net pay|net salary|\\buan\\b|\\besic\\b|"
        r"designation|employee\\s*id|emp\\.?\\s*code",
        re.IGNORECASE,
    )

    if _AADHAAR_PATTERN.search(text) and _AADHAAR_CARD_ANCHORS.search(text) \\
            and not _PAYSLIP_SIGNALS.search(text):
        combined["Aadhaar"] = max(combined.get("Aadhaar", 0.0), 0.55)'''

    if old not in text:
        print("WARNING: classifier.py — exact block not found, skipping (check manually).")
        return
    CLASSIFIER.write_text(text.replace(old, new), encoding="utf-8")
    print("classifier.py patched.")

def patch_extractor():
    text = EXTRACTOR.read_text(encoding="utf-8")
    changed = False

    # Stop name regexes crossing line breaks: \s+ -> [ \t]+ in the relevant patterns
    for pat_name in ["NAME_RE", "NAME_CAPS_RE", "MR_NAME_RE", "MR_NAME_CAPS_RE"]:
        pattern = re.compile(rf'({pat_name}\s*=\s*re\.compile\(\s*r?["\'].*?["\']\s*(?:,.*?)?\))', re.DOTALL)
        m = pattern.search(text)
        if m:
            block = m.group(1)
            fixed_block = block.replace(r"\s+", r"[ \t]+")
            text = text.replace(block, fixed_block)
            changed = True
        else:
            print(f"WARNING: {pat_name} not found, skipping.")

    # Replace Aadhaar number extraction to require proximity to the word "aadhaar"
    if "AADHAAR_LABELED_RE" not in text:
        # Insert the new regex near the top (after imports) and note manual wiring needed
        insertion = '''
AADHAAR_LABELED_RE = re.compile(
    r"aadha[ae]?r\\s*(?:no\\.?|number)?\\s*[:\\-]?\\s*(\\d{4}[\\s\\-]?\\d{4}[\\s\\-]?\\d{4})",
    re.IGNORECASE,
)
'''
        text = text.rstrip() + "\n" + insertion
        changed = True
        print("Added AADHAAR_LABELED_RE. You still need to manually swap your existing")
        print("'first 12-digit number in document' extraction call to use AADHAAR_LABELED_RE.search(text)")
        print("instead — paste the surrounding function if you want me to do that swap too.")

    if changed:
        EXTRACTOR.write_text(text, encoding="utf-8")
        print("extractor.py patched.")
    else:
        print("extractor.py — no changes applied.")

if __name__ == "__main__":
    patch_classifier()
    patch_extractor()
    print("\nDone. Restart uvicorn, then re-run /api/process or a rescan to reclassify existing docs.")