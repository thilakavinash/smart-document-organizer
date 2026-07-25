path = r"frontend\src\routes\index.tsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

# Remove the unused trend variable declaration
trend_line = "  const trend = stats.processing_trend ?? [];\n"
c1 = content.count(trend_line)
content = content.replace(trend_line, "", 1)

# Remove the unused Clock import line
clock_line = "  Clock,\n"
c2 = content.count(clock_line)
content = content.replace(clock_line, "", 1)

print("trend declaration found:", c1, "time(s)")
print("Clock import found:", c2, "time(s)")

if content != orig:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("File updated.")
else:
    print("No changes made.")
