
import json
import sys

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    updates_count = 0

    for idx, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'markdown':
            source = "".join(cell['source'])
            new_source_lines = list(cell['source']) # Working with list of strings
            modified = False

            # 1. Introduction Table (Cell 0 usually)
            if "| Step | Description |" in source:
                new_lines = []
                for line in new_source_lines:
                    if "| 2 | Isosbestic regression" in line:
                        new_lines.append("| 2 | Isosbestic regression (Motion Correction) **[Optional]** |\n")
                    elif "| 3 | Rolling baseline correction" in line:
                        new_lines.append("| 3 | **(Skipped)** Rolling baseline correction |\n")
                    elif "| 4 | dF/F calculation" in line:
                        new_lines.append("| 4 | **Z-Score** dF/F calculation |\n")
                    elif "| 5 | Event-aligned signal extraction" in line:
                        new_lines.append("| 5 | Event-aligned signal extraction (**Z-Score**) |\n")
                    else:
                        new_lines.append(line)
                
                if new_lines != new_source_lines:
                    new_source_lines = new_lines
                    modified = True
                    print("Updated Introduction Table.")

            # 2. Step 2 Title
            if "## Step 2 — Isosbestic Regression" in source:
                new_lines = []
                for line in new_source_lines:
                    if "## Step 2 — Isosbestic Regression" in line:
                        new_lines.append("## Step 2 — Isosbestic Regression (Motion / Photobleach Correction) [Optional]\n")
                        new_lines.append("\n> **Note:** Set `DO_MOTION_CORRECTION = False` inside the cell to skip this step.\n")
                    else:
                        new_lines.append(line)
                
                if new_lines != new_source_lines:
                    new_source_lines = new_lines
                    modified = True
                    print("Updated Step 2 Title.")

            # 3. Step 4 Title
            if "## Step 4 — dF/F Calculation" in source:
                new_lines = []
                for line in new_source_lines:
                    if "## Step 4 — dF/F Calculation" in line:
                        new_lines.append("## Step 4 — Z-Score dF/F Calculation\n")
                        new_lines.append("\n> **Note:** Calculates standard dF/F and **Z-Score** (using 60s baseline). Z-Score is used for subsequent analysis.\n")
                    else:
                        new_lines.append(line)
                
                if new_lines != new_source_lines:
                    new_source_lines = new_lines
                    modified = True
                    print("Updated Step 4 Title.")
            
            # 4. Step 5 Title (Optional, check if needs explicit update beyond previous bulk update)
            # The previous scripts might not have touched markdown *titles* for Step 5 if they were in markdown cells.
            if "## Step 5 — Load Events" in source:
                 new_lines = []
                 for line in new_source_lines:
                    if "## Step 5 — Load Events" in line:
                        new_lines.append("## Step 5 — Load Events & Extract Z-Score Signals\n")
                    else:
                        new_lines.append(line)
                 if new_lines != new_source_lines:
                    new_source_lines = new_lines
                    modified = True
                    print("Updated Step 5 Title.")

            # 5. Diagnostic Checklist (Last cell usually)
            if "## Diagnostic Checklist" in source:
                new_lines = []
                for line in new_source_lines:
                    if "| 3 Baseline |" in line:
                        new_lines.append("| 3 Baseline | (Skipped) |\n")
                    elif "| 4 dF/F |" in line:
                        new_lines.append("| 4 Z-Score | Signal centered near 0 (σ), transients visible |\n")
                    else:
                        new_lines.append(line)
                
                if new_lines != new_source_lines:
                    new_source_lines = new_lines
                    modified = True
                    print("Updated Diagnostic Checklist.")

            if modified:
                nb['cells'][idx]['source'] = new_source_lines
                updates_count += 1

    if updates_count > 0:
        with open(nb_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1)
        print(f"Success: Updated {updates_count} markdown cells.")
    else:
        print("No markdown cells required updates (or patterns not found).")

except Exception as e:
    print(f"Error: {e}")
