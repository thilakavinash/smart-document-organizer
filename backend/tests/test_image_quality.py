import os
import sys
import cv2

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

sys.path.insert(0, PROJECT_ROOT)

from app.services.image_processing.quality import assess_quality
from app.services.image_processing.enhancement import enhance

image_path = "tests/sample_bill.jpg"

result = assess_quality(image_path)
print(result)

image = cv2.imread(image_path)

enhanced = enhance(image)

os.makedirs("uploads", exist_ok=True)

cv2.imwrite(
    "uploads/enhanced_sample_bill.jpg",
    enhanced
)

print("Done!")