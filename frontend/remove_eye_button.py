path = r"src\routes\documents.tsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

anchor = """                        <Button asChild variant="ghost" size="icon" title="View">
                          <Link to="/documents/$id" params={{ id: String(d.id) }}>
                            <Eye className="h-4 w-4" />
                          </Link>
                        </Button>
"""

count = content.count(anchor)
print("Eye/View button block found:", count, "time(s)")

content = content.replace(anchor, "", 1)

if content != orig:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("documents.tsx updated.")
else:
    print("No changes made.")
