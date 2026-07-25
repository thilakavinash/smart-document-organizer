import cv2
import easyocr
import time

reader = easyocr.Reader(["en"], gpu=False)

img = cv2.imread(
    r"C:\Users\a\Downloads\organized_documents (7)\Electricity_Bill\Electricity_Bill_DharamVeerPuri_Jun2025.jpg"
)

for threshold in [0.7, 0.5, 0.3]:
    start = time.time()

    result = reader.readtext(
        img,
        detail=1,
        paragraph=False,
        batch_size=8,
        text_threshold=threshold,
    )

    end = time.time()

    print(
        f"text_threshold={threshold}  "
        f"time={end-start:.2f}s  "
        f"boxes={len(result)}"
    )