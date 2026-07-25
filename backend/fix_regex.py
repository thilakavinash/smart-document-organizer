import re

path = r"app\ai_engine\ner\extractor.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

replacements = [
    (r"Mr|Mrs|Ms|Dr|Shri|Smt)\.?[ \t]+)?\"", r"Mr|Mrs|Ms|Dr|Shri|Smt)\.?[ \t]*)?\""),
    (r"Mr|Mrs|Ms|Dr|Shri|Smt)\.?\s+)?\"", r"Mr|Mrs|Ms|Dr|Shri|Smt)\.?\s*)?\""),
    (r"{1,3})\",\n    re.MULTILINE | re.IGNORECASE", r"{0,3})\",\n    re.MULTILINE | re.IGNORECASE"),
    (r"{1,3})\",\n    re.IGNORECASE", r"{0,3})\",\n    re.IGNORECASE"),
]

count = 0
for old, new in replacements:
    n = content.count(old)
    print(f"Found {n} occurrence(s) of pattern: {old!r}")
    content = content.replace(old, new)
    count += n

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Total replacements made:", count)
