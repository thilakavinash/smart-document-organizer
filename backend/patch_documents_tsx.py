path = r"..\frontend\src\routes\documents.tsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# --- 1. Add FolderDown icon to the lucide-react import ---
old_icons = "  FileSpreadsheet,\n  FileText,\n  Archive,\n} from \"lucide-react\";"
new_icons = "  FileSpreadsheet,\n  FileText,\n  Archive,\n  FolderDown,\n} from \"lucide-react\";"
c1 = content.count(old_icons)
print("icon import block found:", c1, "time(s)")
if c1 == 1:
    content = content.replace(old_icons, new_icons, 1)
else:
    print("ABORTED step 1 - icon import block not found")
    raise SystemExit

# --- 2. Add the per-type download button right after the type Select block ---
old_select_block = '''              <SelectContent>
                <SelectItem value="all">All types</SelectItem>
                {types.map((t) => (
                  <SelectItem key={t} value={t}>
                    {t}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select
              value={dup}'''

new_select_block = '''              <SelectContent>
                <SelectItem value="all">All types</SelectItem>
                {types.map((t) => (
                  <SelectItem key={t} value={t}>
                    {t}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {type !== "all" && (
              <Button variant="outline" asChild>
                <a href={api.downloadByTypeUrl(type)} target="_blank" rel="noreferrer">
                  <FolderDown className="h-4 w-4" /> Download {type} ZIP
                </a>
              </Button>
            )}
            <Select
              value={dup}'''

c2 = content.count(old_select_block)
print("type select block found:", c2, "time(s)")
if c2 == 1:
    content = content.replace(old_select_block, new_select_block, 1)
else:
    print("ABORTED step 2 - type select block not found")
    raise SystemExit

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("documents.tsx updated successfully.")
