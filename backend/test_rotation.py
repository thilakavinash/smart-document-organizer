import sys
sys.path.insert(0, '.')
from PIL import Image
from app.ai_engine.ocr.ocr_service import _ocr_pass

img = Image.open('aadhaar_test.jpg').convert('RGB')

for angle in (0, 90, 180, 270):
    candidate = img.rotate(angle, expand=True) if angle else img
    words, confs, conf = _ocr_pass(candidate, 'eng', psm=3)
    print(f'--- angle {angle} ---')
    print('conf:', conf, '| words:', len(words))
    print(' '.join(words)[:200])
    print()
