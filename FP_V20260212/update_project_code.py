import json
import os

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"
backup_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps_backup_v2.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

# Save backup
with open(backup_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

print(f"Backup saved to {backup_path}")

changes_made = 0

for cell in nb['cells']:
    source_lines = cell.get('source', [])
    source_text = "".join(source_lines)
    
    # 1. Update DATA_DIR in Step 1
    if "DATA_DIR = './Data'" in source_text:
        print("Updating DATA_DIR...")
        new_source = []
        for line in source_lines:
            if "DATA_DIR = './Data'" in line:
                new_source.append(line.replace("./Data", "./doric"))
            else:
                new_source.append(line)
        cell['source'] = new_source
        changes_made += 1

    # 2. Add Export to Step 6
    if "# Prioritize detrended > filtered > downsampled" in source_text and "plt.show()" in source_text and "Motion_Correction.svg" not in source_text:
        print("Adding export to Step 6...")
        new_source = []
        for line in source_lines:
            if "plt.show()" in line:
                # Add savefig before show
                indent = line.split("plt.show()")[0] # capture indentation
                export_code = [
                    f"{indent}# Export Plot\n",
                    f"{indent}if file_selector.file_name:\n",
                    f"{indent}    fname = os.path.splitext(file_selector.file_name)[0]\n",
                    f"{indent}    save_path = os.path.join('./results', f'{{fname}}_Motion_Correction.svg')\n",
                    f"{indent}    plt.savefig(save_path, format='svg')\n",
                    f"{indent}    print(f'Saved plot to {{save_path}}')\n",
                    line
                ]
                new_source.extend(export_code)
            else:
                new_source.append(line)
        cell['source'] = new_source
        changes_made += 1

    # 3. Add Export to Step 10
    if "Step 10  PSTH" in source_text and "plt.show()" in source_text and "PSTH_{etype}.svg" not in source_text:
        print("Adding export to Step 10...")
        new_source = []
        for line in source_lines:
            if "plt.show()" in line:
                # Add savefig before show
                indent = line.split("plt.show()")[0]
                export_code = [
                    f"{indent}# Export Plot\n",
                    f"{indent}if file_selector.file_name:\n",
                    f"{indent}    fname = os.path.splitext(file_selector.file_name)[0]\n",
                    f"{indent}    save_path = os.path.join('./results', f'{{fname}}_PSTH_{{etype}}.svg')\n",
                    f"{indent}    plt.savefig(save_path, format='svg')\n",
                    f"{indent}    print(f'Saved plot to {{save_path}}')\n",
                    line
                ]
                new_source.extend(export_code)
            else:
                new_source.append(line)
        cell['source'] = new_source
        changes_made += 1

if changes_made > 0:
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print(f"Successfully applied {changes_made} changes.")
else:
    print("No changes needed or matching patterns not found.")
