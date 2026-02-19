import json

with open('lever-doric-psth.ipynb', 'r') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    print(f"Cell {i}: {cell['cell_type']}")
