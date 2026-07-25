path = r"src\routes\documents.tsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

anchor = """                        <Button asChild variant="ghost" size="icon" title="Download">
                          <a href={api.downloadUrl({ id: d.id })} target="_blank" rel="noreferrer">
                            <Download className="h-4 w-4" />
                          </a>
                        </Button>
"""

new_button = """                        <Button asChild variant="ghost" size="icon" title="Open">
                          <a href={api.fileUrl(d.id)} target="_blank" rel="noreferrer">
                            <ExternalLink className="h-4 w-4" />
                          </a>
                        </Button>
"""

if anchor not in content:
    print("ANCHOR NOT FOUND - aborting")
else:
    content = content.replace(anchor, new_button + anchor, 1)

    old_import_line = "  Download,"
    new_import_line = "  Download,\n  ExternalLink,"
    if old_import_line in content:
        content = content.replace(old_import_line, new_import_line, 1)
    else:
        print("Download import line not found - check icon import manually")

    if content != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print("documents.tsx updated.")
    else:
        print("No changes made.")
