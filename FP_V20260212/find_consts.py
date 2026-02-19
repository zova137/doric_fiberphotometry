import json

nb_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'
output_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/time_consts_loc.py'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

with open(output_path, 'w', encoding='utf-8') as out:
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            if 'TIME_BEFORE =' in source or 'TIME_BEFORE=' in source:
                 out.write(f"\n# --- Found in Cell {i} ---\n")
                 out.write(source)
                 out.write("\n# --- End Cell ---\n")
