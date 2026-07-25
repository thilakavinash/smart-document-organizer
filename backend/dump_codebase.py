import sys, os, platform
sys.path.insert(0, '.')

files_to_dump = [
    "app/ai_engine/ocr/ocr_service.py",
    "app/api/process.py",
    "app/ai_engine/classification/classifier.py",
    "app/ai_engine/folder_manager/folder_manager.py",
    "app/ai_engine/ner/extractor.py",
    "app/config.py",
    "app/core/config.py",
    "app/settings.py",
]

with open("codebase_dump.txt", "w", encoding="utf-8") as out:
    out.write(f"PYTHON: {sys.version}\n")
    out.write(f"CPU COUNT: {os.cpu_count()}\n")
    try:
        import torch
        out.write(f"TORCH CUDA AVAILABLE: {torch.cuda.is_available()}\n")
    except ImportError:
        out.write("TORCH: not installed\n")
    try:
        import easyocr
        out.write(f"EASYOCR: installed\n")
    except ImportError:
        out.write("EASYOCR: not installed (pytesseract only?)\n")
    out.write("\n" + "="*80 + "\n\n")

    for path in files_to_dump:
        out.write(f"{'='*80}\nFILE: {path}\n{'='*80}\n")
        if os.path.exists(path):
            with open(path, encoding="utf-8", errors="ignore") as f:
                out.write(f.read())
        else:
            out.write("(not found at this path)\n")
        out.write("\n\n")

print("done -> codebase_dump.txt")
