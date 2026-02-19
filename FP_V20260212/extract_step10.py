import json

nb_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'
output_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/extracted_step10_source.py'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

found_header = False
code_extracted = False

with open(output_path, 'w', encoding='utf-8') as out_f:
    for cell in nb['cells']:
        source = ''.join(cell['source'])
        
        if cell['cell_type'] == 'markdown':
            if 'Step 10' in source:
                found_header = True
                out_f.write(f"# Found Step 10 Header: {source.strip()}\n")
                continue
        
        # Check if this code cell looks like the PSTH generation
        if cell['cell_type'] == 'code' and found_header:
            # We assume the code cell immediately following Step 10 header or close to it is the one
            # Alternatively, check for keywords
            if 'pivot_table' in source or 'groupby' in source or 'create_psth_data' in source or 'plot_psth' in source:
                 out_f.write("\n# --- CODE CELL CONTENT ---\n")
                 out_f.write(source)
                 out_f.write("\n# --- END CODE CELL ---\n")
                 code_extracted = True
                 # We assume there is mainly one big block for Step 10, but let's grab a couple if they follow
                 # For now, let's stop after one big chunk to inspect
                 if len(source) > 100: 
                     break

print(f"Extraction complete. Found header: {found_header}, Code extracted: {code_extracted}")
