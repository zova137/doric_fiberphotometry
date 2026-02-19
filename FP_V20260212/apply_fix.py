
import json
import sys

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

# The code to inject into the diagnostics cell
fix_code = [
    "from performance_utils import plot_motion_diagnostics\n",
    "\n",
    "# Step 2.1: Advanced Motion Correction Diagnostics\n",
    "\n",
    "# --- LOCALLY DEFINE VARIABLES FOR DIAGNOSTICS ---\n",
    "# Prioritize detrended > filtered > downsampled\n",
    "if 'grabda_detrended' in state:\n",
    "    g_diag = state['grabda_detrended']\n",
    "    i_diag = state['isos_detrended']\n",
    "    print('Diagnostics using DETRENDED data')\n",
    "elif 'grabda_filtered' in state:\n",
    "    g_diag = state['grabda_filtered']\n",
    "    i_diag = state['isos_filtered']\n",
    "    print('Diagnostics using DENOISED data')\n",
    "else:\n",
    "    g_diag = grabda_down\n",
    "    i_diag = isos_down\n",
    "    print('Diagnostics using DOWNSAMPLED data')\n",
    "\n",
    "grabda_arr = g_diag['Data'].values\n",
    "isos_arr   = i_diag['Data'].values\n",
    "time_arr   = g_diag['Time'].values\n",
    "# ------------------------------------------------\n",
    "\n",
    "fs_est = 1.0 / np.median(np.diff(time_arr))\n",
    "plot_motion_diagnostics(time_arr, grabda_arr, isos_arr, fs=fs_est, window_s=20.0, step_s=1.0)"
]

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    # Find Cell 17 (index 17 based on previous inspection, but let's be robust)
    # We look for the cell containing "plot_motion_diagnostics" and "Step 2.1"
    target_idx = -1
    for i, cell in enumerate(nb['cells']):
        source = "".join(cell['source'])
        if "plot_motion_diagnostics" in source and "Step 2.1" in source:
            target_idx = i
            break
    
    if target_idx != -1:
        print(f"Applying fix to Cell {target_idx}...")
        nb['cells'][target_idx]['source'] = fix_code
        
        with open(nb_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1)
        print("Success: Notebook updated.")
    else:
        print("Error: Target diagnostics cell not found.")

except Exception as e:
    print(f"Error: {e}")
