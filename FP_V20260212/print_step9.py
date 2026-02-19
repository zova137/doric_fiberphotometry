import json

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

print("--- STEP 9 FULL CODE (Cell 27) ---")
# Find cell with "Step 9" and "manual baseline" or similar
step9_idx = -1
for i, cell in enumerate(nb['cells']):
    txt = "".join(cell.get('source', []))
    if "Step 9" in txt and "Baseline" in txt and "def plot_step" in txt:
        step9_idx = i
        try:
            print(txt.encode('ascii', 'ignore').decode())
        except:
             pass
        break

if step9_idx == -1:
    print("Could not find Step 9 code cell.")

print("\n--- STEP 10 FULL CODE (Cell 28-ish) ---")
# Find Step 10 PSTH
for i, cell in enumerate(nb['cells']):
    txt = "".join(cell.get('source', []))
    if "Step 10" in txt and "PSTH" in txt and "plot" in txt:
        try:
            print(txt.encode('ascii', 'ignore').decode())
        except:
            pass
        # Also print next cell if it's code, might be relevant
        if i + 1 < len(nb['cells']):
             print("\n--- NEXT CELL ---")
             try:
                print("".join(nb['cells'][i+1].get('source', [])).encode('ascii', 'ignore').decode())
             except:
                pass
        break
