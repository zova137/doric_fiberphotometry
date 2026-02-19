import json

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    source_lines = cell.get('source', [])
    source_text = "".join(source_lines)
    
    if "Step 9" in source_text or "centralize_signals" in source_text:
        print(f"\n--- FOUND IN CELL {i} ---")
        try:
            print("".join(source_lines[:20]).encode('ascii', 'ignore').decode())
        except:
            pass
