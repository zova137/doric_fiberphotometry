
import json
import sys

nb_path = r'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

# Updated code for Step 4 (including 'Data' column fix)
new_code_lines = [
    "# 1. Standard dF/F\n",
    "# Note: 'residual' and 'baseline' are guaranteed from Step 2\n",
    "dff = residual / baseline\n",
    "\n",
    "# 2. Z-Score dF/F (User Requested Method)\n",
    "# \"z-score using a baseline period, e.g. first 60s\"\n",
    "BASELINE_WINDOW = 60.0 # seconds\n",
    "\n",
    "mask_base = time_arr <= BASELINE_WINDOW\n",
    "if np.sum(mask_base) > 10: # Ensure we have data\n",
    "    mu = np.nanmean(residual[mask_base])\n",
    "    sd = np.nanstd(residual[mask_base])\n",
    "    print(f'Z-Score Baseline (0-{BASELINE_WINDOW}s): Mean={mu:.4f}, Std={sd:.4f}')\n",
    "else:\n",
    "    print('⚠ Warning: Not enough data in baseline window. Using full signal statistics.')\n",
    "    mu = np.nanmean(residual)\n",
    "    sd = np.nanstd(residual)\n",
    "\n",
    "zdff = (residual - mu) / (sd + 1e-12)\n",
    "\n",
    "# Save variables\n",
    "state['dff']  = dff\n",
    "state['zdff'] = zdff\n",
    "\n",
    "# Create DataFrame for export/plotting if needed later\n",
    "# FIX: Added 'Data' column mapped to Z-Score for downstream compatibility\n",
    "signal_df = pd.DataFrame({'Time': time_arr, 'Data': zdff, 'dFF': dff, 'zSS': zdff})\n",
    "\n",
    "# --- PLOTTING ---\n",
    "mask = time_arr <= PLOT_WINDOW\n",
    "fig, axes = plt.subplots(3, 1, figsize=(14, 9), sharex=True)\n",
    "\n",
    "# Plot 1: Residual / Corrected Signal\n",
    "axes[0].plot(time_arr[mask], residual[mask], lw=0.8, color='teal', label='Residual (Motion-Corrected)')\n",
    "axes[0].set_title('Step 4a — Residual Signal (GrabDA - Baseline)', fontweight='bold')\n",
    "axes[0].set_ylabel('Amplitude (a.u.)')\n",
    "axes[0].legend(loc='upper right')\n",
    "\n",
    "# Plot 2: Standard dF/F\n",
    "axes[1].plot(time_arr[mask], dff[mask], lw=0.8, color='navy')\n",
    "axes[1].axhline(0, color='k', lw=0.5, ls='--')\n",
    "axes[1].set_title('Step 4b — Standard dF/F', fontweight='bold')\n",
    "axes[1].set_ylabel('dF/F')\n",
    "\n",
    "# Plot 3: Z-Score\n",
    "axes[2].plot(time_arr[mask], zdff[mask], lw=0.8, color='darkorange', label='Z-Score')\n",
    "axes[2].axhline(0, color='k', lw=0.5, ls='--')\n",
    "# Show baseline region\n",
    "axes[2].axvspan(0, BASELINE_WINDOW, color='gray', alpha=0.15, label=f'Baseline (0-{BASELINE_WINDOW}s)')\n",
    "axes[2].set_title('Step 4c — Z-Score dF/F', fontweight='bold')\n",
    "axes[2].set_ylabel('Z-Score (σ)')\n",
    "axes[2].set_xlabel('Time (s)')\n",
    "axes[2].legend(loc='upper right')\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.show()\n",
    "\n",
    "print(f'✓ dF/F Range:   [{dff.min():.3f}, {dff.max():.3f}]')\n",
    "print(f'✓ Z-Score Range: [{zdff.min():.3f}, {zdff.max():.3f}]')"
]

try:
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    target_idx = -1
    for i, cell in enumerate(nb['cells']):
        source = "".join(cell['source'])
        # Identify Step 4 code cell: contains "dff = residual / baseline"
        if "dff = residual / baseline" in source:
            target_idx = i
            break
            
    if target_idx != -1:
        print(f"Applying Z-Score fix to Cell {target_idx}...")
        nb['cells'][target_idx]['source'] = new_code_lines
        
        with open(nb_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1)
        print("Success: Notebook updated (Step 4 fixed).")
    else:
        print("Error: Target Step 4 cell not found.")

except Exception as e:
    print(f"Error: {e}")
