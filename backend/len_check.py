from app.ai_engine.ocr import ocr_service
import pytesseract
from PIL import Image, ImageOps

# Reuse whatever tesseract path config ocr_service.py already sets up
path = r"processed_documents\Unclassified\Unclassified_Mar2012.jpg"
img = Image.open(path)
img = ImageOps.exif_transpose(img)

data = pytesseract.image_to_data(img, config="--psm 3 --oem 3 -l eng", output_type=pytesseract.Output.DICT)
words = [t for t in data["text"] if t.strip()]
text = " ".join(words)
print("English-only pass length:", len(text.strip()))
print("First 200 chars:", text[:200])
