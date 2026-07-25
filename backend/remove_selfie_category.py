import re

# --- 1. classifier.py: remove the sparse-text Selfie boost block ---
path1 = r"app\ai_engine\classification\classifier.py"
with open(path1, "r", encoding="utf-8") as f:
    content1 = f.read()

old_block = """    # Sparse-text boost: selfies/photos produce very little REAL OCR text.
    # Neither raw token count nor "looks alphabetic with a vowel" works here:
    # blurry-photo OCR hallucinates dozens of short garbage fragments (e.g.
    # "wae", "Shas", "Gelt") that pass those checks purely by chance. What
    # garbled noise almost never produces is an EXACT match of a common
    # English function/document word - those need several consecutive
    # letters to land correctly, which is far less likely by coincidence.
    _common_word_hits = sum(
        1 for w in _COMMON_ENGLISH_WORDS
        if re.search(r"\\b" + w + r"\\b", lowered_full_text)
    )
    _best_so_far = max(combined.values()) if combined else 0.0
    if _common_word_hits < 3 and _best_so_far < 0.15:
        combined["Selfie"] = max(combined.get("Selfie", 0.0), 0.20)
"""

count1 = content1.count(old_block)
print("classifier.py: sparse-text boost block found", count1, "time(s)")
if count1 == 1:
    content1 = content1.replace(old_block, "", 1)
    with open(path1, "w", encoding="utf-8") as f:
        f.write(content1)
    print("classifier.py updated.")
else:
    print("ABORTED classifier.py edit - block not found exactly once, please check manually")

# --- 2. keywords.py: remove the Selfie keyword entry ---
path2 = r"app\ai_engine\classification\keywords.py"
with open(path2, "r", encoding="utf-8") as f:
    content2 = f.read()

old_kw = """    "Selfie": [
        "selfie", "front camera", "portrait mode", "camera roll",
        "photo taken", "taken with", "img_", "dsc_", "dcim",
        "snapshot", "mugshot", "face photo", "profile photo",
    ],
"""

count2 = content2.count(old_kw)
print("keywords.py: Selfie keyword block found", count2, "time(s)")
if count2 == 1:
    content2 = content2.replace(old_kw, "", 1)
else:
    print("ABORTED keywords.py keyword edit - block not found exactly once, please check manually")
    count2 = 0

# --- 3. keywords.py: remove the Selfie weight entry ---
old_weight = '    "Selfie":            30,\n'
count3 = content2.count(old_weight)
print("keywords.py: Selfie weight line found", count3, "time(s)")
if count3 == 1:
    content2 = content2.replace(old_weight, "", 1)
else:
    print("Weight line not found with that exact spacing - trying looser match")
    loose = re.findall(r'^\s*"Selfie":\s*\d+,\s*$', content2, re.MULTILINE)
    print("Loose matches found:", loose)
    count3 = 0

if count2 == 1 or count3 == 1:
    with open(path2, "w", encoding="utf-8") as f:
        f.write(content2)
    print("keywords.py updated.")

print("Done.")
