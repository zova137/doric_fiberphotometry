import json
import re

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

print("--- Final Step Check ---")
for i, cell in enumerate(nb['cells']):
    source_lines = cell.get('source', [])
    for line in source_lines:
        if "Step " in line and ("#" in line or "##" in line or "print" in line or "title" in line):
            try:
                print(f"{line.strip().encode('ascii', 'ignore').decode()}")
            except:
                pass
