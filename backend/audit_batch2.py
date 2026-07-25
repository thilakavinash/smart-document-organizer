import os
from app.ai_engine.ocr.ocr_service import extract_text
from app.ai_engine.classification.classifier import classify

folder = r"processed_documents\Unclassified"
files = sorted([f for f in os.listdir(folder) if f.lower().endswith(('.jpg','.jpeg','.png'))])

print(f"TOTAL FILES IN FOLDER: {len(files)}")

for f in files[60:120]:
    path = os.path.join(folder, f)
    try:
        result = extract_text(path, lang="eng")
        text = result.get("text", "")
        words = text.strip().split()
        cl = classify(text)
        print(f"FILE: {f}")
        print(f"  CLASSIFY: {cl['document_type']} ({cl['confidence']})")
        print(f"  TEXT: {' '.join(words[:20])}")
        print()
    except Exception as e:
        print(f"ERROR: {f}: {e}")
