import json

with open('rescan_all_result.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print('Total:', data.get('total'))
print('Reclassified (type changed):', data.get('reclassified'))
print()

type_changes = {}
failures = []
for r in data.get('results', []):
    if r.get('changed') and r.get('old_type') != r.get('new_type'):
        key = f"{r.get('old_type')} -> {r.get('new_type')}"
        type_changes[key] = type_changes.get(key, 0) + 1
    reason = r.get('reason', '')
    if reason and ('missing' in reason or 'error' in reason):
        failures.append(r)

print('=== Type change breakdown ===')
for k, v in sorted(type_changes.items(), key=lambda x: -x[1]):
    print(f'{v:4d}  {k}')

print()
print(f'=== Skipped/failed documents: {len(failures)} ===')
for f_ in failures[:30]:
    print(f_.get('id'), '-', f_.get('reason'))
if len(failures) > 30:
    print(f'... and {len(failures) - 30} more')
