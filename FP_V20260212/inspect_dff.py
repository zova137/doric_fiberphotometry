
import json
import sys

# Force utf-8 for stdout
sys.stdout.reconfigure(encoding='utf-8')

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    for i, cell in enumerate(nb['cells']):
        source = "".join(cell['source'])
        # Look for Step 2 (Motion Correction) and Step 4 (dF/F)
        if "Step 2" in source or "residual =" in source or "dff =" in source or "Isosbestic Regression" in source or "Motion / Photobleach" in source:
            print(f"\n--- Cell {i} ({cell['cell_type']}) ---")
            print(source[:800] + "..." if len(source) > 800 else source)

except Exception as e:
    print(f"Error: {e}")
