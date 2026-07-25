path = r"app\ai_engine\classification\classifier.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

old_block = """        hits = 0
        structural_hits = 0
        for kw in keywords:
            # Word-boundary match - prevents short keywords like "lic" from matching
            # inside unrelated words like "applications"
            prefix = r"\\b" if kw[0].isalnum() else ""
            suffix = r"\\b" if kw[-1].isalnum() else ""
            pattern = prefix + re.escape(kw) + suffix
            if re.search(pattern, lowered):
                hits += 1
                if kw in _BANK_STATEMENT_STRUCTURAL_KEYWORDS:
                    structural_hits += 1"""

new_block = """        hits = 0
        structural_hits = 0
        strong_hits = 0
        weak_hits = 0
        for kw in keywords:
            # Word-boundary match - prevents short keywords like "lic" from matching
            # inside unrelated words like "applications"
            prefix = r"\\b" if kw[0].isalnum() else ""
            suffix = r"\\b" if kw[-1].isalnum() else ""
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
        hits = strong_hits + (weak_hits if strong_hits > 0 else 0)"""

count = content.count(old_block)
print("Old block found:", count, "time(s)")

if count == 1:
    content = content.replace(old_block, new_block, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("classifier.py updated.")
else:
    print("ABORTED - block not found exactly once, check manually")
