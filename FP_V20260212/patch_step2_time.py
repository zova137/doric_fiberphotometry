import json
import shutil

nb_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'
backup_path = nb_path + '.bak_step2'

# Create backup
shutil.copy2(nb_path, backup_path)
print(f"Backed up notebook to {backup_path}")

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

found_count = 0
for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        source = cell['source']
        new_source = []
        modified = False
        
        for line in source:
            if "TIME_BEFORE =" in line and "5" in line:
                new_source.append("TIME_BEFORE = getattr(config, 'psth_time_before', 5)\n")
                modified = True
                print("Patched TIME_BEFORE")
            elif "TIME_AFTER  =" in line and "5" in line: # Note the double space in original
                new_source.append("TIME_AFTER  = getattr(config, 'psth_time_after', 5)\n")
                modified = True
                print("Patched TIME_AFTER")
            # Handle variations just in case formatting differs slightly
            elif "TIME_AFTER =" in line and "5" in line:
                new_source.append("TIME_AFTER  = getattr(config, 'psth_time_after', 5)\n")
                modified = True
                print("Patched TIME_AFTER (variant)")
            else:
                new_source.append(line)
        
        if modified:
            cell['source'] = new_source
            found_count += 1

if found_count > 0:
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
    print(f"Successfully patched {found_count} cells in the notebook.")
else:
    print("Could not find TIME_BEFORE/TIME_AFTER lines to patch.")
