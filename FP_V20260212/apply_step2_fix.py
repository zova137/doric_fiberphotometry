
import json
import sys

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

# New code for Step 2
new_code_lines = [
    "# Prioritize detrended > filtered > downsampled\n",
    "if 'grabda_detrended' in state:\n",
    "    grabda_df = state['grabda_detrended']\n",
    "    isos_df   = state['isos_detrended']\n",
    "    print('Using DETRENDED data from Step 1.6')\n",
    "elif 'grabda_filtered' in state:\n",
    "    grabda_df = state['grabda_filtered']\n",
    "    isos_df   = state['isos_filtered']\n",
    "    print('Using DENOISED data from Step 1.5')\n",
    "else:\n",
    "    grabda_df = grabda_down\n",
    "    isos_df   = isos_down\n",
    "    print('Using DOWNSAMPLED data from Step 1')\n",
    "\n",
    "grabda_arr = grabda_df['Data'].values\n",
    "isos_arr   = isos_df['Data'].values\n",
    "time_arr   = grabda_df['Time'].values\n",
    "\n",
    "# --- SETTINGS ---\n",
    "DO_MOTION_CORRECTION = True  # Set to False to skip\n",
    "# ----------------\n",
    "\n",
    "if DO_MOTION_CORRECTION:\n",
    "    # Regression: Uncorrected ~ a * Isos + b\n",
    "    X = np.vstack([isos_arr, np.ones_like(isos_arr)]).T\n",
    "    a, b = np.linalg.lstsq(X, grabda_arr, rcond=None)[0]\n",
    "    fitted = a * isos_arr + b\n",
    "    f_corrected = grabda_arr - fitted\n",
    "    \n",
    "    baseline = fitted\n",
    "    residual = f_corrected\n",
    "    print(f'Regression: GrabDA ~ {a:.4f} * Isos + {b:.4f}')\n",
    "else:\n",
    "    print('Skipping Motion Correction. Using median baseline.')\n",
    "    # Simple dF/F baseline = median\n",
    "    median_val = np.median(grabda_arr)\n",
    "    baseline = np.full_like(grabda_arr, median_val)\n",
    "    fitted = baseline # For plotting consistency\n",
    "    \n",
    "    # Residual is just signal - constant baseline\n",
    "    residual = grabda_arr - baseline\n",
    "    f_corrected = residual\n",
    "    a, b = 0.0, median_val\n",
    "\n",
    "# Save variables for Step 4 (dF/F calc)\n",
    "state['residual'] = residual\n",
    "state['baseline'] = baseline\n",
    "state['time_arr'] = time_arr # Backup\n",
    "\n",
    "# Plotting full signal (mask removed)\n",
    "fig, axes = plt.subplots(3, 1, figsize=(14, 8), sharex=True)\n",
    "axes[0].plot(time_arr, grabda_arr, lw=0.8, color='green',  label='GrabDA')\n",
    "axes[0].plot(time_arr, fitted,     lw=0.8, color='purple', alpha=0.7, label=f'Baseline (Fit/Median)')\n",
    "axes[0].set_title('Step 2a — Signal vs Baseline', fontweight='bold')\n",
    "axes[0].set_ylabel('Fluorescence (a.u.)')\n",
    "axes[0].legend()\n",
    "\n",
    "axes[1].plot(time_arr, isos_arr, lw=0.8, color='purple')\n",
    "axes[1].set_title('Step 2b — Isosbestic (405 nm)', fontweight='bold')\n",
    "axes[1].set_ylabel('Fluorescence (a.u.)')\n",
    "\n",
    "axes[2].plot(time_arr, f_corrected, lw=0.8, color='teal')\n",
    "axes[2].axhline(0, color='k', lw=0.5, ls='--')\n",
    "axes[2].set_title('Step 2c — Corrected Signal (Residual)', fontweight='bold')\n",
    "axes[2].set_ylabel('Residual (a.u.)')\n",
    "axes[2].set_xlabel('Time (s)')\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.show()"
]

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    target_idx = -1
    for i, cell in enumerate(nb['cells']):
        source = "".join(cell['source'])
        # Identify Step 2 cell by unique content
        if "Prioritize detrended" in source and "Isosbestic Regression" not in source and "Step 1.6" in source:
             # The cell starts with "Prioritize detrended"
            target_idx = i
            break
            
    if target_idx != -1:
        print(f"Applying fix to Cell {target_idx}...")
        nb['cells'][target_idx]['source'] = new_code_lines
        
        with open(nb_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1)
        print("Success: Notebook updated (Step 2).")
    else:
        # Fallback search if exact match fails
        print("Exact match not found. Searching looser...")
        for i, cell in enumerate(nb['cells']):
            source = "".join(cell['source'])
            if "np.linalg.lstsq" in source and "Step 2" in "".join(nb['cells'][i-1].get('source', [])): # Check previous markdown
                target_idx = i
                break
        
        if target_idx != -1:
            print(f"Applying fix to Cell {target_idx} (Fallback match)...")
            nb['cells'][target_idx]['source'] = new_code_lines
            with open(nb_path, 'w', encoding='utf-8') as f:
                json.dump(nb, f, indent=1)
            print("Success: Notebook updated (Step 2).")
        else:
            print("Error: Target Step 2 cell not found.")

except Exception as e:
    print(f"Error: {e}")
