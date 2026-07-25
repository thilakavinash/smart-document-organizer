import os
from PIL import Image
from app.ai_engine.ocr.ocr_service import extract_text

folder = r"processed_documents\Unclassified"
files = sorted([f for f in os.listdir(folder) if f.lower().endswith(('.jpg','.jpeg','.png'))])

empty_files = []
for f in files:
    path = os.path.join(folder, f)
    try:
        result = extract_text(path, lang="eng")
        text = result.get("text", "").strip()
        if not text:
            empty_files.append((f, "empty_text"))
    except Exception as e:
        empty_files.append((f, f"ERROR: {e}"))

print(f"Total files: {len(files)}")
print(f"Empty/error files: {len(empty_files)}")
print()

for f, reason in empty_files:
    path = os.path.join(folder, f)
    try:
        img = Image.open(path)
        w, h = img.size
        mode = img.mode
        # Check if image is suspiciously blank (near-uniform color)
        small = img.convert("L").resize((50, 50))
        pixels = list(small.getdata())
        avg = sum(pixels) / len(pixels)
        variance = sum((p - avg) ** 2 for p in pixels) / len(pixels)
        print(f"{f} | {reason} | size={w}x{h} mode={mode} | brightness_avg={avg:.1f} variance={variance:.1f}")
    except Exception as e:
        print(f"{f} | {reason} | IMAGE OPEN FAILED: {e}")
