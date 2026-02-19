import json
import os

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

print(f"Loading {nb_path}...")
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

edits_made = 0

print("Scanning cells...")
for cell in nb['cells']:
    if cell['cell_type'] != 'code':
        continue
    
    source = cell.get('source', [])
    new_source = []
    cell_modified = False
    
    for line in source:
        original_line = line
        
        # --- Fix Step 1.5: Filtering ---
        if "state['isos_filtered'] = isos_down.copy()" in line:
            line = line.replace("isos_down.copy()", "state['isos_down'].copy()")
        if "state['grabda_filtered'] = grabda_down.copy()" in line:
            line = line.replace("grabda_down.copy()", "state['grabda_down'].copy()")
            
        if "= lowpass_filter(isos_down['Data']" in line:
            line = line.replace("lowpass_filter(isos_down['Data']", "lowpass_filter(state['isos_down']['Data']")
        if "= lowpass_filter(grabda_down['Data']" in line:
            line = line.replace("lowpass_filter(grabda_down['Data']", "lowpass_filter(state['grabda_down']['Data']")
            
        # --- Fix Step 1.6: Bleaching Correction ---
        # Look for the else block fallback
        if "g_in = grabda_down" in line:
            line = line.replace("g_in = grabda_down", "g_in = state['grabda_down']")
        if "i_in = isos_down" in line:
            line = line.replace("i_in = isos_down", "i_in = state['isos_down']")
            
        new_source.append(line)
        if line != original_line:
            cell_modified = True
            print(f"  Modified: {original_line.strip()} -> {line.strip()}")
            
    if cell_modified:
        cell['source'] = new_source
        edits_made += 1

if edits_made > 0:
    print(f"Saving notebook with {edits_made} modified cells...")
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
    print("Success! Notebook patched.")
else:
    print("No matching lines found to patch. Note: Indentation must match exactly if relied upon, but simple string replacement was used here.")
