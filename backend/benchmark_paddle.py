import time
import cv2
from paddleocr import PaddleOCR

ocr = PaddleOCR(
    use_angle_cls=False,
    lang="en",
)

img = cv2.imread(
    r"C:\Users\a\Downloads\organized_documents (7)\Electricity_Bill\Electricity_Bill_DharamVeerPuri_Jun2025.jpg"
)

start = time.perf_counter()

result = ocr.ocr(img, cls=False)

elapsed = time.perf_counter() - start

print("=" * 50)
print("OCR Time:", round(elapsed, 2), "seconds")
print("=" * 50)

print("Detected lines:", len(result[0]))

for line in result[0][:10]:
    print(line[1][0])