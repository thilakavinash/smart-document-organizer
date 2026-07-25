import os
from app.ai_engine.ocr.ocr_service import extract_text
from app.ai_engine.classification.classifier import classify

folder = r"uploads\564d07f8-44dd-40c5-9173-74601ea97f10"

# Accept everything the real pipeline supports, plus the two mislabeled stragglers
known_exts = ('.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp', '.webp',
              '.heic', '.heif', '.gif', '.pdf', '.docx')

all_files = os.listdir(folder)
files = sorted([f for f in all_files if f.lower().endswith(known_exts)])
skipped = sorted([f for f in all_files if not f.lower().endswith(known_exts)])

print(f"TOTAL FILES IN FOLDER: {len(all_files)}")
print(f"RECOGNIZED EXTENSION:  {len(files)}")
print(f"UNRECOGNIZED EXTENSION: {len(skipped)} -> {skipped}")
print()

low_word_count = 0
classified_count = 0
unclassified_count = 0
errors = 0
category_counts = {}

for f in files:
    path = os.path.join(folder, f)
    try:
        result = extract_text(path, lang="eng")
        text = result.get("text", "")
        words = text.strip().split()
        if len(words) < 8:
            low_word_count += 1
            print(f"FILE: {f}")
            print(f"  LOW_OCR_WORDS: {len(words)} words extracted | ocr_error={result.get('error')}")
            print(f"  TEXT: {' '.join(words)}")
            print()
            continue
        cl = classify(text)
        doc_type = cl['document_type']
        category_counts[doc_type] = category_counts.get(doc_type, 0) + 1
        if doc_type == "Unclassified":
            unclassified_count += 1
        else:
            classified_count += 1
        print(f"FILE: {f}")
        print(f"  CLASSIFY: {doc_type} ({cl['confidence']})")
        print(f"  TEXT: {' '.join(words[:20])}")
        print()
    except Exception as e:
        errors += 1
        print(f"ERROR: {f}: {e}")
        print()

print("=" * 50)
print(f"SUMMARY: total_recognized={len(files)} classified_ok={classified_count} "
      f"unclassified={unclassified_count} low_ocr_words={low_word_count} errors={errors}")
print()
print("BY CATEGORY:")
for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
    print(f"  {cat}: {count}")