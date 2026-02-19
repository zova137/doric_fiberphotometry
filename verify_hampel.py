import json

with open('lever-doric-psth.ipynb', 'r') as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
found = False
for i, cell in enumerate(nb['cells']):
    source_str = ''.join(cell.get('source', []))
    if 'Hampel' in source_str:
        print(f"Found Hampel in cell {i}")
        found = True
        break

if not found:
    print("Hampel filter cell NOT found.")
