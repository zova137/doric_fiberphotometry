
import json
import sys

# Force utf-8 for stdout
sys.stdout.reconfigure(encoding='utf-8')

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    print(f"Loaded notebook with {len(nb['cells'])} cells.")

    for i, cell in enumerate(nb['cells']):
        source = "".join(cell['source'])
        # Simplified filter to find relevant code
        if "Step 2" in source or "downsample" in source.lower() or "time_arr" in source or "Isosbestic" in source:
            print(f"\n--- Cell {i} ({cell['cell_type']}) ---")
            # Print content, replacing errors just in case
            try:
                print(source[:500] + "..." if len(source) > 500 else source)
            except Exception as e:
                print(f"Printing error: {e}")

except Exception as e:
    print(f"Error: {e}")
