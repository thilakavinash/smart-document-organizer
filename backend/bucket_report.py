import json, re
from collections import Counter

with open("accuracy_report.json", "r", encoding="utf-8") as f:
    report = json.load(f)

buckets = Counter()
examples = {}

for r in report:
    text = r.get("text_snippet", "")
    doc_type = r.get("doc_type", "UNKNOWN")
    issues = r.get("issues") or [r.get("issue")]

    if "NO_NAME" in issues:
        if re.search(r"\bName\b", text, re.IGNORECASE):
            b = f"{doc_type}: has 'Name' word but regex missed it"
        elif re.search(r"\b(Account\s*holder|Consumer\s*Name|Employee\s*Name|EMPLOYEE\s*ID)\b", text, re.IGNORECASE):
            b = f"{doc_type}: alt label present (Account holder/Employee)"
        elif re.search(r"[A-Z]{2,}\s+[A-Z]{2,}\s+[A-Z]{2,}", text):
            b = f"{doc_type}: all-caps name likely present, no label"
        elif len(re.findall(r"[^\x00-\x7F]", text)) > 20:
            b = f"{doc_type}: heavy non-ASCII/garbled OCR"
        else:
            b = f"{doc_type}: no visible name in snippet (may be legit)"
    else:
        b = f"{doc_type}: {','.join(issues)}"

    buckets[b] += 1
    examples.setdefault(b, r["id"])

print(f"Total failure categories: {len(buckets)}")
print()
for b, count in buckets.most_common(30):
    print(f"{count:4d}  {b}   (e.g. id {examples[b]})")
