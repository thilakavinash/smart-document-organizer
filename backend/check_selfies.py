import os
from app.ai_engine.ocr.ocr_service import extract_text

folder = r"processed_documents\Unclassified"
files = [f for f in os.listdir(folder) if f.lower().endswith(('.jpg','.jpeg','.png'))][:60]

for f in files:
    path = os.path.join(folder, f)
    try:
        result = extract_text(path, lang="eng")
        text = result.get("text", "")
        words = text.strip().split()
        if len(words) < 8:
            print(f"LOW TEXT ({len(words)} words): {f}")
            print("  Sample:", " ".join(words[:15]))
            print()
    except Exception as e:
        print(f"ERROR: {f}: {e}")
