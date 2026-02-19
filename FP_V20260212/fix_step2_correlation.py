import json

nb_path = 'FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Find index of Step 2 code cell
step2_idx = -1
for i, cell in enumerate(nb['cells']):
    src = ''.join(cell.get('source', []))
    if "np.linalg.lstsq(X, grabda_arr" in src and "Step 2" in src:
        step2_idx = i
        break

if step2_idx != -1:
    print(f"Found Step 2 at index {step2_idx}. Inserting correlation cell after it.")
    
    # New cell to compute correlation
    new_cell = {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Verification: Compute correlation between GrabDA and Isosbestic signals\n",
            "r = np.corrcoef(grabda_arr, isos_arr)[0, 1]\n",
            "print(f\"Correlation (r) between GrabDA and Isosbestic: {r:.4f}\")"
        ]
    }
    
    # Insert after Step 2
    nb['cells'].insert(step2_idx + 1, new_cell)
    
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Notebook saved with correlation cell.")
else:
    print("Step 2 cell not found. Cannot insert.")
