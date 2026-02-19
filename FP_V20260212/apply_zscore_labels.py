
import json
import sys

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    # Helper function to replace labels in a source string
    def update_labels(source_list):
        new_source = []
        for line in source_list:
            # Update specific plotting lines
            line = line.replace("label='dF/F'", "label='Z-Score'")
            line = line.replace("set_ylabel('dF/F')", "set_ylabel('Z-Score (σ)')")
            line = line.replace("set_ylabel('dF/F (baseline-subtracted)')", "set_ylabel('Z-Score (baseline-subtracted)')")
            line = line.replace("Step 5 — dF/F with event markers", "Step 5 — Z-Score with event markers")
            
            # Catch-all for other dF/F labels in titles/axis if specific replacements missed
            # but being careful not to break variable names if any exist (though dF/F is usually a string in these contexts)
            
            new_source.append(line)
        return new_source

    count = 0
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = cell['source']
            original_source = "".join(source)
            
            # Check if this cell looks like Step 5, 6, or 7 plotting
            if "Step 5" in original_source or "Step 6" in original_source or "Step 7" in original_source or "EventProcessor" in original_source:
                new_source = update_labels(source)
                if new_source != source:
                    nb['cells'][i]['source'] = new_source
                    count += 1
                    print(f"Updated labels in Cell {i}")

    if count > 0:
        with open(nb_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1)
        print(f"Success: Updated {count} cells with Z-Score labels.")
    else:
        print("No cells matched for update.")

except Exception as e:
    print(f"Error: {e}")
