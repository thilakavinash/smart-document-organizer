import sys
sys.path.insert(0, '.')
from app.ai_engine.classification.classifier import DOCUMENT_KEYWORDS, NEGATIVE_KEYWORDS, _AADHAAR_PATTERN
print('--- AADHAAR KEYWORDS ---')
print(DOCUMENT_KEYWORDS.get('Aadhaar'))
print()
print('--- AADHAAR NEGATIVE KEYWORDS ---')
print(NEGATIVE_KEYWORDS.get('Aadhaar'))
print()
print('--- AADHAAR REGEX PATTERN ---')
print(_AADHAAR_PATTERN.pattern)
