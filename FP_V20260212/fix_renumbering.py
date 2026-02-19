import json
import re

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

print(f"Reloading {nb_path}...")
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Logical Mapping:
# Current (Post-Previous Script execution potentially messed up) -> Desired
# The previous script might have turned Step 7 -> Step 9 due to chaining.
# Let's inspect the CURRENT state first via print, then decide.
# Actually, I will just write a robust re-mapper that regex matches "Step X" and maps X -> Y.

# Desired final state mapping based on Keywords:
# "Load Raw" -> Step 1
# "Downsampling" -> Step 2
# "Artifact" -> Step 3
# "Denoising" -> Step 4
# "Bleaching" -> Step 5
# "Diagnostics" -> Step 6
# "Isosbestic Regression" -> Step 7
# "Signal vs Baseline" -> Step 7a
# "Z-Score" -> Step 8
# "Load Events" -> Step 9
# "Events" in title -> Step 9
# "Baseline Subtraction" -> Step 9
# "PSTH" -> Step 10

def remap_line(line):
    # Use keyword based checks to enforce correct numbering regardless of current number
    if "Step" not in line:
        return line
        
    new_line = line
    
    # 1. Load
    if "Load Raw" in line or "Raw GrabDA" in line or "Raw Isosbestic" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 1 ", new_line)
        
    # 2. Downsample
    elif "Downsampling" in line or "DOWNSAMPLED" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 2 ", new_line)
        
    # 3. Artifact
    elif "Artifact" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 3 ", new_line)
        
    # 4. Filter
    elif "Denoising" in line or "DENOISED" in line or "Filtering" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 4 ", new_line)
        
    # 5. Bleaching
    elif "Bleaching" in line or "Detrending" in line or "DETRENDED" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 5 ", new_line)
        
    # 6. Diagnostics
    elif "Diagnostics" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 6 ", new_line)
        
    # 7. Motion Correction / Regression
    elif "Isosbestic Regression" in line or "Signal vs Baseline" in line or "Corrected Signal" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 7 ", new_line)
        if "Signal vs Baseline" in line: new_line = new_line.replace("Step 7 ", "Step 7a ")
        if "Isosbestic (405 nm)" in line and "Step" in line: new_line = re.sub(r"Step \d+[a-z]? ", "Step 7b ", new_line)
        if "Corrected Signal" in line: new_line = new_line.replace("Step 7 ", "Step 7c ")

    # 8. Z-Score
    elif "Z-Score" in line:
        # Distinguish between Calculation (8) and Extraction (9)
        if "Calculation" in line or "Residual Signal" in line or "Standard dF/F" in line:
             new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 8 ", new_line)
             if "Residual Signal" in line: new_line = new_line.replace("Step 8 ", "Step 8a ")
             if "Standard dF/F" in line: new_line = new_line.replace("Step 8 ", "Step 8b ")
             if "Step 8c" not in line and "Z-Score dF/F" in line: new_line = new_line.replace("Step 8 ", "Step 8c ")
        elif "Extract" in line or "event markers" in line or "extracted" in line:
             new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 9 ", new_line)
        elif "Z-Score dF/F" in line and "Step 8c" not in new_line: # Fallback
             new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 8 ", new_line)

    # 9. Events / Baseline
    elif "Events" in line or "Baseline Subtraction" in line or "baseline subtraction" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 9 ", new_line)
        if "BEFORE baseline" in line: new_line = new_line.replace("Step 9 ", "Step 9a ")
        if "AFTER baseline" in line: new_line = new_line.replace("Step 9 ", "Step 9b ")
        
    # 10. PSTH
    elif "PSTH" in line:
        new_line = re.sub(r"Step \d+(\.\d+)?[^\w]", "Step 10 ", new_line)

    return new_line

changes = 0
for cell in nb['cells']:
    source = cell.get('source', [])
    new_source = []
    
    for line in source:
        processed = remap_line(line)
        if processed != line:
            changes += 1
            try:
                print(f"Fixing: {line.strip().encode('ascii', 'ignore').decode()} -> {processed.strip().encode('ascii', 'ignore').decode()}")
            except:
                pass
        new_source.append(processed)
    cell['source'] = new_source

if changes > 0:
    print(f"Saving notebook with {changes} corrected lines...")
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
else:
    print("No further changes needed.")
