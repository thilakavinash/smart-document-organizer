import sys
sys.path.insert(0, '.')
from app.ai_engine.classification import classifier as c

with open("gst_boost_check.txt", "w", encoding="utf-8") as f:
    f.write(f"_REGEX_MATCH_BOOST: {c._REGEX_MATCH_BOOST}\n\n")
    f.write("_REGEX_LABEL_TO_CATEGORY:\n")
    for k, v in c._REGEX_LABEL_TO_CATEGORY.items():
        f.write(f"  {k} -> {v}\n")
