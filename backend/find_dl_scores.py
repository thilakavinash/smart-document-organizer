from app.ai_engine.ocr.ocr_service import extract_with_fallback
from app.ai_engine.classification.classifier import _rule_based_scores, _semantic_scores
from app.config import settings

path = r"processed_documents\Driving_License\Driving_License_JioFiber.png"
result = extract_with_fallback(path)
text = result["ocr_result"]["text"]

rule_scores = _rule_based_scores(text)
print("RULE SCORES:", rule_scores)

if settings.USE_SENTENCE_TRANSFORMERS:
    semantic_scores = _semantic_scores(text)
    print("SEMANTIC SCORES:", semantic_scores)
else:
    print("USE_SENTENCE_TRANSFORMERS is OFF")
