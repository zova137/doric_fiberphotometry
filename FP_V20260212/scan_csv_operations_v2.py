import json
import sys

# Force utf-8 output for Windows console
sys.stdout.reconfigure(encoding='utf-8')

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    source_lines = cell.get('source', [])
    source = "".join(source_lines)
    if ".csv" in source:
        print(f"--- Cell {i} (CSV Reference) ---")
        print(source)
