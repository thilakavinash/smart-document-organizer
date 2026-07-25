path = r"src\lib\api.ts"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

anchor = "  downloadUrl: (params: Record<string, unknown> = {}) =>\n    `${API_BASE}/api/export/download-organized${qs(params)}`,\n"

new_helper = "  fileUrl: (id: string | number) => `${API_BASE}/api/documents/${id}/file`,\n"

if anchor not in content:
    print("ANCHOR NOT FOUND - aborting")
else:
    content = content.replace(anchor, anchor + new_helper, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("api.ts updated.")
