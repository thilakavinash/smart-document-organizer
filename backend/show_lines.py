with open("app/ai_engine/classification/classifier.py", encoding="utf-8") as f:
    lines = f.readlines()

with open("classifier_lines_150_180.txt", "w", encoding="utf-8") as out:
    for i in range(150, 181):
        if i < len(lines):
            out.write(f"{i+1}: {repr(lines[i])}\n")
