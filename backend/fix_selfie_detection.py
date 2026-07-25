path = r"app\ai_engine\classification\classifier.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

old_block = """    # Sparse-text boost: selfies/photos produce very little OCR text.
    # If word count is tiny and no other category scored meaningfully, nudge Selfie.
    _word_count = len(text.split())
    _best_so_far = max(combined.values()) if combined else 0.0
    if _word_count < 20 and _best_so_far < 0.15:
        combined["Selfie"] = max(combined.get("Selfie", 0.0), 0.20)"""

new_block = """    # Sparse-text boost: selfies/photos produce very little REAL OCR text.
    # Raw whitespace-token count is unreliable here: blurry photos often make
    # the OCR engine hallucinate dozens of junk tokens (single letters, symbols,
    # fragments) out of noise pixels, so a plain word-count check misses them.
    # Instead, count only tokens that look like real words (alphabetic, length
    # >= 3, contains a vowel) and judge sparseness on that.
    _real_word_re = re.compile(r"^[A-Za-z]{3,}$")
    _vowel_re = re.compile(r"[aeiouAEIOU]")
    _real_word_count = sum(
        1 for tok in text.split()
        if _real_word_re.match(tok) and _vowel_re.search(tok)
    )
    _best_so_far = max(combined.values()) if combined else 0.0
    if _real_word_count < 8 and _best_so_far < 0.15:
        combined["Selfie"] = max(combined.get("Selfie", 0.0), 0.20)"""

count = content.count(old_block)
print("Old block found:", count, "time(s)")

if count == 1:
    content = content.replace(old_block, new_block, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("classifier.py updated.")
else:
    print("ABORTED - block not found exactly once, check manually")
