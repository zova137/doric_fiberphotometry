import json

notebook_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

found_step = False
count = 0

print("Scanning for Step 1.6...")

for cell in nb['cells']:
    source = ''.join(cell.get('source', []))
    
    if 'Step 1.6' in source:
        print("\n--- FOUND STEP 1.6 METADATA/HEADER ---")
        print(source)
        found_step = True
        continue
        
    if found_step and cell['cell_type'] == 'code':
        print("\n--- STEP 1.6 CODE IMPLEMENTATION ---")
        print(source)
        count += 1
        if count >= 2: # Print this one and maybe the next one just in case
            break
