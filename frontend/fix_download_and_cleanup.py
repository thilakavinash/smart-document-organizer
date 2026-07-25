import re

api_path = r"src\lib\api.ts"
with open(api_path, "r", encoding="utf-8") as f:
    api_content = f.read()

api_orig = api_content
old_helper = "  fileUrl: (id: string | number) => `${API_BASE}/api/documents/${id}/file`,\n"
new_helper = "  fileUrl: (id: string | number, download = false) => `${API_BASE}/api/documents/${id}/file${download ? \"?download=true\" : \"\"}`,\n"
if old_helper in api_content:
    api_content = api_content.replace(old_helper, new_helper, 1)
    print("api.ts fileUrl helper updated.")
else:
    print("api.ts fileUrl helper NOT FOUND - check manually")
if api_content != api_orig:
    with open(api_path, "w", encoding="utf-8") as f:
        f.write(api_content)

doc_path = r"src\routes\documents.tsx"
with open(doc_path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

old_download = """                        <Button asChild variant="ghost" size="icon" title="Download">
                          <a href={api.downloadUrl({ id: d.id })} target="_blank" rel="noreferrer">
                            <Download className="h-4 w-4" />
                          </a>
                        </Button>
"""
new_download = """                        <Button asChild variant="ghost" size="icon" title="Download">
                          <a href={api.fileUrl(d.id, true)} target="_blank" rel="noreferrer">
                            <Download className="h-4 w-4" />
                          </a>
                        </Button>
"""
if old_download in content:
    content = content.replace(old_download, new_download, 1)
    print("Row Download button fixed to use single-file endpoint.")
else:
    print("OLD DOWNLOAD BLOCK NOT FOUND - check manually")

# remove unused Eye import if truly unused
if content.count("Eye") == 0:
    pass
elif re.search(r"[^a-zA-Z]Eye[^a-zA-Z]", content).group(0).strip() and "Eye," in content and content.count("Eye") == 1:
    content = content.replace("  Eye,\n", "", 1)
    print("Removed unused Eye import.")

# remove unused Link import/usage only if no <Link remains
if "<Link" not in content:
    content = content.replace('import { createFileRoute, Link } from "@tanstack/react-router";', 'import { createFileRoute } from "@tanstack/react-router";', 1)
    print("Removed unused Link import.")
else:
    print("Link still used elsewhere - left as is.")

if content != orig:
    with open(doc_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("documents.tsx updated.")
else:
    print("No changes made to documents.tsx.")
