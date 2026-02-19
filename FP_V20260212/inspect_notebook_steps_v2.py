import json
import sys

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"
out_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\notebook_inspection.txt"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

with open(out_path, "w", encoding="utf-8") as out:
    for i, cell in enumerate(nb['cells']):
        source = "".join(cell.get('source', []))
        if "FileSelector(" in source or "FileSelector (" in source:
             out.write(f"--- Cell {i} (FileSelector Instantiation) ---\n")
             out.write(source + "\n\n")
        if "Step 6" in source or "Motion Correction" in source: # improved search
             if "savefig" in source or "plt.show" in source:
                 out.write(f"--- Cell {i} (Step 6 Plotting) ---\n")
                 out.write(source + "\n\n")
        if "Step 10" in source or "PSTH" in source:
             if "savefig" in source or "plt.show" in source:
                 out.write(f"--- Cell {i} (Step 10 Plotting) ---\n")
                 out.write(source + "\n\n")
