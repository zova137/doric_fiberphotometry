import json
import re

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Define replacements (Order matters! Specific before general)
replacements = [
    # --- Step 1: Load ---
    ("Step 0 ", "Step 1 "),
    
    # --- Step 2: Downsample ---
    ("Step 1 ", "Step 2 "),
    ("Using DOWNSAMPLED data from Step 1", "Using DOWNSAMPLED data from Step 2"),
    ("Step 1 input", "Step 2 input"),
    
    # --- Step 3: Artifacts ---
    ("Step 2 ", "Step 3 "),
    ("Step 1.1", "Step 3"),
    ("Step 1.1 ", "Step 3 "),
    
    # --- Step 4: Denoising ---
    ("Step 3 ", "Step 4 "),
    ("Step 1.5", "Step 4"),
    ("Step 1.5 input", "Step 4 input"),
    ("Using DENOISED data from Step 1.5", "Using DENOISED data from Step 4"),
    
    # --- Step 5: Bleaching ---
    ("Step 4 ", "Step 5 "),
    ("Step 1.6", "Step 5"),
    ("Step 1.6 input", "Step 5 input"),
    ("Using DETRENDED data from Step 1.6", "Using DETRENDED data from Step 5"),
    
    # --- Step 6: Diagnostics ---
    ("Step 5 ", "Step 6 "),
    ("Step 2.1", "Step 6"),
    ("Step 2.2", "Step 6"),
    
    # --- Step 7: Motion Correction ---
    ("Step 6 ", "Step 7 "),
    ("Step 2a", "Step 7a"),
    ("Step 2b", "Step 7b"),
    ("Step 2c", "Step 7c"),
    # Careful with "Step 2" generic
    
    # --- Step 8: Z-Score ---
    ("Step 7 ", "Step 8 "),
    ("Step 4 ", "Step 8 "), # Plot titles often use Step 4
    ("Step 4a", "Step 8a"),
    ("Step 4b", "Step 8b"),
    ("Step 4c", "Step 8c"),
    
    # --- Step 9: Events & Baseline ---
    ("Step 8 ", "Step 9 "),
    ("Step 9 ", "Step 9 "), # Baseline usually 9, keep as 9 (merged concept)
    ("Step 5 ", "Step 9 "), # Plot titles often use Step 5 for events
    ("Step 6a", "Step 9a"), # Baseline plots
    ("Step 6b", "Step 9b"),
    
    # --- Step 10: PSTH ---
    ("Step 10 ", "Step 10 "), 
    ("Step 7 ", "Step 10 "), # Plot titles often use Step 7 for PSTH
    
    # Cleanup residue
    ("Step 2 - Artifact", "Step 3 - Artifact"), 
]

total_changes = 0

print("Applying renaming...")

for cell in nb['cells']:
    source = cell.get('source', [])
    new_source = []
    cell_modified = False
    
    for line in source:
        original_line = line
        
        # Apply all replacements to the line
        for old, new in replacements:
            if old in line:
                # Avoid re-replacing things we just replaced (e.g. Step 1 -> Step 2, then Step 2 -> Step 3)
                # A simple replace allows this chain. We must be careful.
                # However, with "Step X " (space) we are safer.
                # But "Step 1.5" -> "Step 4".
                # To prevent chaining, we use a placeholder strategy or single pass with regex?
                # For simplicity here, I will rely on the order and specific string matching.
                # BUT "Step 1 " -> "Step 2 ". Then "Step 2 " -> "Step 3 ". This IS a problem.
                pass
        
        # Safer strategy: Regex with callback? Or distinct replacements?
        # Actually, since the mapping is complex, let's do specific unique keys first?
        # No, let's just do it manually with if/elif for specific phrases found in my scan.
        
        # Specific known strings from scan:
        
        # S0 -> S1
        if "Step 0" in line:
            line = line.replace("Step 0", "Step 1")
            
        # S1 -> S2 (Downsampling)
        elif "Step 1 " in line and "Step 1.1" not in line and "Step 1.5" not in line and "Step 1.6" not in line:
             line = line.replace("Step 1 ", "Step 2 ")
        elif "Step 1" in line and "Step 1.1" not in line and "Step 1.5" not in line and "Step 1.6" not in line and "downsampled" in line.lower():
             line = line.replace("Step 1", "Step 2")

        # S1.1 -> S3 (Artifacts)
        if "Step 1.1" in line:
            line = line.replace("Step 1.1", "Step 3")
        if "Step 2 " in line and "Artifact" in line: # Fallback if titled Step 2
            line = line.replace("Step 2 ", "Step 3 ")

        # S1.5 -> S4 (Denoise)
        if "Step 1.5" in line:
            line = line.replace("Step 1.5", "Step 4")
        if "Step 3 " in line and "Filtering" in line:
            line = line.replace("Step 3 ", "Step 4 ")

        # S1.6 -> S5 (Bleach)
        if "Step 1.6" in line:
            line = line.replace("Step 1.6", "Step 5")
        if "Step 4 " in line and "Bleaching" in line:
            line = line.replace("Step 4 ", "Step 5 ")

        # S2.1/2.2 -> S6 (Diag)
        if "Step 2.1" in line:
            line = line.replace("Step 2.1", "Step 6")
        if "Step 2.2" in line:
            line = line.replace("Step 2.2", "Step 6")
        if "Step 5" in line and "Motion" in line:
            line = line.replace("Step 5", "Step 6")

        # S6/2 -> S7 (Motion Correction)
        if "Step 6 " in line and "Isosbestic" in line:
            line = line.replace("Step 6 ", "Step 7 ")
        if "Step 2a" in line: line = line.replace("Step 2a", "Step 7a")
        if "Step 2b" in line: line = line.replace("Step 2b", "Step 7b")
        if "Step 2c" in line: line = line.replace("Step 2c", "Step 7c")

        # S7/4 -> S8 (ZScore)
        if "Step 7 " in line and "Z-Score" in line:
            line = line.replace("Step 7", "Step 8")
        if "Step 4 " in line and "Z-Score" in line: # Plot title conflict
            line = line.replace("Step 4 ", "Step 8 ")
        if "Step 4a" in line: line = line.replace("Step 4a", "Step 8a")
        if "Step 4b" in line: line = line.replace("Step 4b", "Step 8b")
        if "Step 4c" in line: line = line.replace("Step 4c", "Step 8c")

        # S8 -> S9 (Events)
        if "Step 8 " in line:
            line = line.replace("Step 8 ", "Step 9 ")
        if "Step 5 " in line and "Z-Score" in line: # Plot title conflict "Step 5 - Z-Score with event..."
            line = line.replace("Step 5 ", "Step 9 ")

        # S9 -> S9 (Baseline) - Merge?
        if "Step 9 " in line:
            line = line.replace("Step 9 ", "Step 9 ") # No change needed if already 9
        if "Step 6a" in line: line = line.replace("Step 6a", "Step 9a")
        if "Step 6b" in line: line = line.replace("Step 6b", "Step 9b")

        # S10 -> S10 (PSTH)
        if "Step 7 " in line and "PSTH" in line:
            line = line.replace("Step 7 ", "Step 10 ")

        new_source.append(line)
        if line != original_line:
            cell_modified = True
            try:
                print(f"  Change: {original_line.strip().encode('ascii', 'ignore').decode()} -> {line.strip().encode('ascii', 'ignore').decode()}")
            except:
                pass
            total_changes += 1
            
    if cell_modified:
        cell['source'] = new_source

if total_changes > 0:
    print(f"Saving notebook with {total_changes} line changes...")
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
else:
    print("No changes required.")
