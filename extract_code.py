import json

with open('lever-doric-psth.ipynb', 'r') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    if i > 10: break
    if cell['cell_type'] == 'code':
        print(f"--- Cell {i} ---")
        print(''.join(cell['source']))
        print("\n")
