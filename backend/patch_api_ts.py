path = r"..\frontend\src\lib\api.ts"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old = '''  downloadUrl: (params: Record<string, unknown> = {}) =>
    `${API_BASE}/api/export/download-organized${qs(params)}`,'''

new = '''  downloadUrl: (params: Record<string, unknown> = {}) => {
    const format = params.format as string | undefined;
    if (format === "csv") return `${API_BASE}/api/export/csv`;
    if (format === "excel") return `${API_BASE}/api/export/excel`;
    return `${API_BASE}/api/export/download-organized`;
  },
  downloadByTypeUrl: (documentType: string) =>
    `${API_BASE}/api/export/download-by-type${qs({ document_type: documentType })}`,'''

count = content.count(old)
print("downloadUrl block found:", count, "time(s)")
if count == 1:
    content = content.replace(old, new, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("api.ts updated successfully.")
else:
    print("ABORTED - block not found exactly once, please check manually")
