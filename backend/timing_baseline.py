import sys, time, os
sys.path.insert(0, '.')
from app.ai_engine.ocr.ocr_service import extract_with_fallback

uploads_dir = "uploads"  # adjust if your real lease/gas/aadhaar test files are elsewhere
test_files = ["lease_test.pdf", "gasbill_test.jpeg", "aadhaar_test.jpg"]

with open("timing_baseline.txt", "w", encoding="utf-8") as out:
    for fname in test_files:
        if not os.path.exists(fname):
            out.write(f"{fname}: SKIPPED (not found)\n")
            continue
        t0 = time.time()
        result = extract_with_fallback(fname)
        elapsed = time.time() - t0
        out.write(f"{fname}: {elapsed:.2f}s | type={result['classification']['document_type']} | conf={result['classification']['confidence']}\n")

print("done -> timing_baseline.txt")
