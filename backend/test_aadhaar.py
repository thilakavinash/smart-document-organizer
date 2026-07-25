import sys
sys.path.insert(0, '.')
from app.ai_engine.ocr.ocr_service import extract_text

result = extract_text('aadhaar_test.jpg')
print('--- TEXT ---')
print(result['text'])
print('--- CONFIDENCE ---')
print(result['confidence'])
