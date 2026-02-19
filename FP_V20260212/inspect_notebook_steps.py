import json

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    source = "".join(cell.get('source', []))
    if "Step 1" in source or "FileSelector" in source:
        print(f"--- Cell {i} (Step 1 Candidate) ---")
        print(source[:500] + "..." if len(source) > 500 else source)
    if "Step 6" in source or "Motion Correction" in source:
        print(f"--- Cell {i} (Step 6 Candidate) ---")
        print(source[:500] + "..." if len(source) > 500 else source)
    if "Step 10" in source or "PSTH" in source:
        print(f"--- Cell {i} (Step 10 Candidate) ---")
        print(source[:500] + "..." if len(source) > 500 else source)
