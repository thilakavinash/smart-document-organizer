import re
content = open(r"app\ai_engine\classification\classifier.py", encoding="utf-8").read()
print("\\b\" + re.escape" in content)
