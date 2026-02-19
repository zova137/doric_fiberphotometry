import json

nb_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source'])
        if 'extract_all_event_types' in source or 'process_event_type' in source or 'EventProcessor' in source:
             print(f"Found match in Cell {i}:")
             print("-" * 20)
             print(source)
             print("-" * 20)
