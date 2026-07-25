path = r"app\ai_engine\classification\classifier.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

old_block = """    # Sparse-text boost: selfies/photos produce very little REAL OCR text.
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

new_block = """    # Sparse-text boost: selfies/photos produce very little REAL OCR text.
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
        combined["Selfie"] = max(combined.get("Selfie", 0.0), 0.20)"""

count = content.count(old_block)
print("Sparse-text block found:", count, "time(s)")

if count == 1:
    content = content.replace(old_block, new_block, 1)
else:
    print("ABORTED - block not found, no changes made")
    raise SystemExit

# add the common-words set and the lowered_full_text variable near the top of classify()
anchor2 = "    rule_scores = _rule_based_scores(text)"
replacement2 = "    lowered_full_text = text.lower()\\n    rule_scores = _rule_based_scores(text)"
c2 = content.count(anchor2)
print("classify() rule_scores line found:", c2, "time(s)")
if c2 == 1:
    content = content.replace(anchor2, replacement2, 1)
else:
    print("ABORTED - rule_scores anchor not found, no changes made")
    raise SystemExit

# add the _COMMON_ENGLISH_WORDS set near the other module-level constants
anchor3 = "_embedder = None"
common_words_def = '''_COMMON_ENGLISH_WORDS = [
    "the", "and", "for", "with", "this", "that", "from", "your", "have",
    "are", "was", "were", "will", "date", "name", "number", "total",
    "amount", "account", "address", "payment", "please", "page", "you",
    "not", "all", "any", "has", "can", "our", "per", "due", "type",
]
'''
c3 = content.count(anchor3)
print("_embedder anchor found:", c3, "time(s)")
if c3 == 1:
    content = content.replace(anchor3, common_words_def + anchor3, 1)
else:
    print("ABORTED - _embedder anchor not found, no changes made")
    raise SystemExit

with open(path, "w", encoding="utf-8") as f:
    f.write(content)
print("classifier.py updated successfully.")
