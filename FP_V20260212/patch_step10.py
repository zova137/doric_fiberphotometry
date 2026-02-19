import json
import shutil

nb_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'
backup_path = nb_path + '.bak_step10'

# Create backup
shutil.copy2(nb_path, backup_path)
print(f"Backed up notebook to {backup_path}")

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

found_count = 0
for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        source = cell['source']
        # Look for the specific loop in Step 10
        # The source is a list of strings (lines)
        
        # We look for the line: "    pivot = centered.pivot_table(index='Time', columns='Event', values='Data')\n"
        # And the previous line: "for etype, centered in centered_events.items():\n"
        
        new_source = []
        i = 0
        while i < len(source):
            line = source[i]
            # Check for the loop
            if "for etype, centered in centered_events.items():" in line:
                new_source.append(line)
                i += 1
                if i < len(source):
                    next_line = source[i]
                    # Check if we are about to pivot
                    if "pivot = centered.pivot_table" in next_line:
                        # Inject rounding
                        print("Found Step 10 loop. Injecting rounding fix.")
                        indent = next_line[:next_line.find("pivot")] # Capture indentation
                        new_source.append(indent + "# Fix floating point jitter for proper pivoting\n")
                        new_source.append(indent + "if 'Time' in centered.columns:\n")
                        new_source.append(indent + "    centered['Time'] = centered['Time'].round(2)\n")
                        new_source.append(next_line)
                        found_count += 1
                    else:
                        new_source.append(next_line)
            else:
                new_source.append(line)
            i += 1
        
        cell['source'] = new_source

if found_count > 0:
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
    print(f"Successfully patched {found_count} locations in the notebook.")
else:
    print("Could not find the target code block to patch.")
