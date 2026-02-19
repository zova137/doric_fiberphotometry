import json

nb_path = 'FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

step2_found = False
step3_found = False

for cell in nb['cells']:
    src = ''.join(cell.get('source', []))
    
    # Identify Step 2 based on unique content
    if "Step 2 — Isosbestic Regression" in src:
        # Step 2 usually is the next code cell, but here we iterate looking for the code content
        pass
    
    # Look for Step 2 code content
    if "np.linalg.lstsq(X, grabda_arr" in src and "axes[0].set_title('Step 2a" in src:
        print("Found Step 2 code cell.")
        
        if "mask = time_arr <= PLOT_WINDOW" in src:
            print("  Removing mask from Step 2...")
            # We replace the source with the version without mask
            new_source = [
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
                "X = np.vstack([isos_arr, np.ones_like(isos_arr)]).T\n",
                "a, b = np.linalg.lstsq(X, grabda_arr, rcond=None)[0]\n",
                "fitted      = a * isos_arr + b\n",
                "f_corrected = grabda_arr - fitted\n",
                "\n",
                "print(f'Regression: GrabDA ≈ {a:.4f} × Isos + {b:.4f}')\n",
                "\n",
                "# Plotting full signal (mask removed)\n",
                "fig, axes = plt.subplots(3, 1, figsize=(14, 8), sharex=True)\n",
                "axes[0].plot(time_arr, grabda_arr, lw=0.8, color='green',  label='GrabDA')\n",
                "axes[0].plot(time_arr, fitted,     lw=0.8, color='purple', alpha=0.7, label=f'Fitted Isos (a={a:.3f})')\n",
                "axes[0].set_title('Step 2a — GrabDA vs Fitted Isosbestic (Motion Correction)', fontweight='bold')\n",
                "axes[0].set_ylabel('Fluorescence (a.u.)')\n",
                "axes[0].legend()\n",
                "\n",
                "axes[1].plot(time_arr, isos_arr, lw=0.8, color='purple')\n",
                "axes[1].set_title('Step 2b — Isosbestic (405 nm)', fontweight='bold')\n",
                "axes[1].set_ylabel('Fluorescence (a.u.)')\n",
                "\n",
                "axes[2].plot(time_arr, f_corrected, lw=0.8, color='teal')\n",
                "axes[2].axhline(0, color='k', lw=0.5, ls='--')\n",
                "axes[2].set_title('Step 2c — Motion-corrected signal', fontweight='bold')\n",
                "axes[2].set_ylabel('ΔF (a.u.)')\n",
                "axes[2].set_xlabel('Time (s)')\n",
                "\n",
                "plt.tight_layout()\n",
                "plt.show()"
            ]
            cell['source'] = new_source
            cell['outputs'] = []
            step2_found = True
        else:
             print("  Step 2 already updated or mask not found.")
             step2_found = True # Mark as found so we don't save if nothing changed

    # Look for Step 3 code content
    if "BASELINE_WINDOW_S" in src and "axes[0].set_title('Step 3 — Rolling Baseline" in src:
        print("Found Step 3 code cell.")
        
        if "mask = time_arr <= PLOT_WINDOW" in src:
            print("  Removing mask from Step 3...")
            new_source = [
                "BASELINE_WINDOW_S   = 60\n",
                "BASELINE_PERCENTILE = 10\n",
                "\n",
                "win = int(BASELINE_WINDOW_S * TARGET_FS)\n",
                "baseline = (pd.Series(f_corrected)\n",
                "              .rolling(win, min_periods=1, center=True)\n",
                "              .quantile(BASELINE_PERCENTILE / 100.0)\n",
                "              .to_numpy())\n",
                "\n",
                "# Plotting full signal (mask removed)\n",
                "fig, axes = plt.subplots(2, 1, figsize=(14, 6), sharex=True)\n",
                "axes[0].plot(time_arr, f_corrected, lw=0.8, color='teal', label='Motion-corrected')\n",
                "axes[0].plot(time_arr, baseline,    lw=1.5, color='red',  label=f'Rolling baseline ({BASELINE_PERCENTILE}th pct, {BASELINE_WINDOW_S}s)')\n",
                "axes[0].set_title('Step 3 — Rolling Baseline Estimation', fontweight='bold')\n",
                "axes[0].set_ylabel('ΔF (a.u.)')\n",
                "axes[0].legend()\n",
                "\n",
                "residual = f_corrected - baseline\n",
                "axes[1].plot(time_arr, residual, lw=0.8, color='steelblue')\n",
                "axes[1].axhline(0, color='k', lw=0.5, ls='--')\n",
                "axes[1].set_title('Step 3 — Signal after baseline subtraction', fontweight='bold')\n",
                "axes[1].set_ylabel('ΔF − baseline (a.u.)')\n",
                "axes[1].set_xlabel('Time (s)')\n",
                "\n",
                "plt.tight_layout()\n",
                "plt.show()"
            ]
            cell['source'] = new_source
            cell['outputs'] = []
            step3_found = True
        else:
            print("  Step 3 already updated or mask not found.")
            step3_found = True

if step2_found or step3_found:
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Notebook saved with updates to Steps 2 and 3.")
else:
    print("No matching cells found to update.")
