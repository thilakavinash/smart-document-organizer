path = r"app\ai_engine\classification\classifier.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

broken = "    lowered_full_text = text.lower()\\n    rule_scores = _rule_based_scores(text)"
fixed = "    lowered_full_text = text.lower()\n    rule_scores = _rule_based_scores(text)"

count = content.count(broken)
print("Broken literal found:", count, "time(s)")

if count == 1:
    content = content.replace(broken, fixed, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Fixed successfully.")
else:
    print("NOT FOUND - check line 166 manually")
