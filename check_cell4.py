import json

with open('lever-doric-psth.ipynb', 'r') as f:
    nb = json.load(f)

print(nb['cells'][4]['source'])
