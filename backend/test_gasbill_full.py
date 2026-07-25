import sys
sys.path.insert(0, '.')
from app.ai_engine.ocr.ocr_service import extract_with_fallback

result = extract_with_fallback('gasbill_test.jpeg')
print('--- TEXT ---')
print(result['ocr_result'].get('text'))
print('--- CLASSIFICATION ---')
print(result['classification'])
