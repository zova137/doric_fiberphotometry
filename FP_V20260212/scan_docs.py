
import json
import sys

# Force utf-8 for stdout
sys.stdout.reconfigure(encoding='utf-8')

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    print(f"Scanning {len(nb['cells'])} cells for documentation updates...\n")

    for i, cell in enumerate(nb['cells']):
        source = "".join(cell['source'])
        
        # Check Markdown cells
        if cell['cell_type'] == 'markdown':
            print(f"--- Cell {i} (Markdown) ---")
            print(source[:500] + "..." if len(source) > 500 else source)
            print("-" * 20)
        
        # Check Code cells for comments related to dF/F, Motion Correction, etc.
        elif cell['cell_type'] == 'code':
            lines = source.split('\n')
            relevant_comments = [line for line in lines if line.strip().startswith('#') and 
                                 ('dF/F' in line or 'Motion' in line or 'Step' in line or 'baseline' in line)]
            if relevant_comments:
                print(f"--- Cell {i} (Code Comments) ---")
                for rc in relevant_comments[:5]: # limit output
                    print(rc)
                print("-" * 20)

except Exception as e:
    print(f"Error: {e}")
