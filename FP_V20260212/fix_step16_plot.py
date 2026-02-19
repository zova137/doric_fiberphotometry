import json

nb_path = 'FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

found = False
for cell in nb['cells']:
    src = ''.join(cell.get('source', []))
    
    # Identify Step 1.6 code cell by content that definitely exists in it
    # AND the mask we want to remove
    if 'detrend_signal' in src and "mask = g_in['Time'] <= PLOT_WINDOW" in src:
        print("Found Step 1.6 code cell with mask.")
        
        # New source code for the cell
        new_source = [
            "from performance_utils import detrend_signal\n",
            "\n",
            "# Source data: Uses Step 1.5 filtered if available, else Step 1 downsampled\n",
            "if 'grabda_filtered' in state:\n",
            "    g_in = state['grabda_filtered']\n",
            "    i_in = state['isos_filtered']\n",
            "    print('Step 1.6 input: Denoised data (Step 1.5)')\n",
            "else:\n",
            "    g_in = grabda_down\n",
            "    i_in = isos_down\n",
            "    print('Step 1.6 input: Raw downsampled data (Step 1)')\n",
            "\n",
            "state['grabda_detrended'] = g_in.copy()\n",
            "state['isos_detrended'] = i_in.copy()\n",
            "\n",
            "# Apply detrending\n",
            "print('Applying double exponential detrending...')\n",
            "state['grabda_detrended']['Data'] = detrend_signal(g_in['Data'].values, method='exp')\n",
            "state['isos_detrended']['Data']   = detrend_signal(i_in['Data'].values, method='exp')\n",
            "\n",
            "# Plotting full signal (mask removed)\n",
            "fig, axes = plt.subplots(2, 1, figsize=(14, 6), sharex=True)\n",
            "\n",
            "# Plot GrabDA\n",
            "axes[0].plot(g_in['Time'], g_in['Data'], lw=0.8, color='lightgreen', label='Input')\n",
            "axes[0].plot(state['grabda_detrended']['Time'], state['grabda_detrended']['Data'], lw=1, color='green', label='Detrended')\n",
            "axes[0].set_title('Step 1.6 — GrabDA Bleaching Correction (Full Trace)', fontweight='bold')\n",
            "axes[0].set_ylabel('Fluorescence (a.u.)')\n",
            "axes[0].legend(loc='upper right')\n",
            "\n",
            "# Plot Isosbestic\n",
            "axes[1].plot(i_in['Time'], i_in['Data'], lw=0.8, color='plum', label='Input')\n",
            "axes[1].plot(state['isos_detrended']['Time'], state['isos_detrended']['Data'], lw=1, color='purple', label='Detrended')\n",
            "axes[1].set_title('Step 1.6 — Isosbestic Bleaching Correction (Full Trace)', fontweight='bold')\n",
            "axes[1].set_ylabel('Fluorescence (a.u.)')\n",
            "axes[1].legend(loc='upper right')\n",
            "axes[1].set_xlabel('Time (s)')\n",
            "\n",
            "plt.tight_layout()\n",
            "plt.show()"
        ]
        cell['source'] = new_source
        cell['outputs'] = [] # Clear outputs to force re-run if needed, and avoid mismatch
        found = True
        print("Step 1.6 updated.")
        break

if found:
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Notebook saved.")
else:
    print("Masked cell not found. It might have been updated already or criteria are wrong.")
