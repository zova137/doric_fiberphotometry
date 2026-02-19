import json

nb_path = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

print(f"Loading {nb_path}...")
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# --- Define New Code Blocks ---

# STEP 9 CODE (Cell 27)
step9_code = [
    "# [MANUAL BASELINE CORRECTION UI]\n",
    "def plot_step9(b_start, b_end, apply_baseline):\n",
    "    global centered_events\n",
    "    # Update config with new baseline window (tuple)\n",
    "    config.baseline_window = (float(b_start), float(b_end))\n",
    "    config.apply_baseline = apply_baseline\n",
    "    \n",
    "    centered_events = {}\n",
    "    clear_output(wait=True)\n",
    "    \n",
    "    if apply_baseline:\n",
    "        print(f'Applying Baseline Correction Window: [{config.baseline_window[0]:.2f}, {config.baseline_window[1]:.2f}] s')\n",
    "    else:\n",
    "        print('Baseline Correction: OFF (Using raw Z-Scores)')\n",
    "    \n",
    "    # Re-process all event types\n",
    "    for etype, signals in all_events.items():\n",
    "        try:\n",
    "            if apply_baseline:\n",
    "                centered = processor.centralize_signals(signals, baseline_window=config.baseline_window)\n",
    "                plot_title_suffix = 'AFTER baseline subtraction'\n",
    "            else:\n",
    "                # Pass through raw signals, pretending they are 'centered' for downstream compatibility\n",
    "                centered = signals.copy()\n",
    "                plot_title_suffix = 'NO baseline subtraction'\n",
    "\n",
    "            centered_events[etype] = centered\n",
    "            \n",
    "            # Plotting\n",
    "            fig, axes = plt.subplots(1, 2, figsize=(14, 4), sharey=True)\n",
    "            \n",
    "            unique_events = signals['Event'].unique()\n",
    "            n_events = len(unique_events)\n",
    "            \n",
    "            for ev_num in unique_events:\n",
    "                # Left: Original Signal (always raw Z)\n",
    "                orig_trace = signals[signals['Event']==ev_num]\n",
    "                axes[0].plot(orig_trace['Time'], orig_trace['Data'], lw=0.6, alpha=0.4, color=colors.get(etype,'gray'))\n",
    "                \n",
    "                # Right: Output Signal (Centered OR Raw)\n",
    "                cent_trace = centered[centered['Event']==ev_num]\n",
    "                axes[1].plot(cent_trace['Time'], cent_trace['Data'], lw=0.6, alpha=0.4, color=colors.get(etype,'gray'))\n",
    "            \n",
    "            for ax in axes:\n",
    "                ax.axvline(0, color='red', lw=1.5, ls='--', label='Event Onset')\n",
    "                if apply_baseline:\n",
    "                    ax.axvspan(config.baseline_window[0], config.baseline_window[1], alpha=0.15, color='blue', label='Baseline Window')\n",
    "                ax.axvspan(config.response_window[0], config.response_window[1], alpha=0.15, color='green', label='Response Window')\n",
    "                ax.set_xlabel('Time relative to event (s)')\n",
    "                ax.set_ylabel('Z-Score')\n",
    "                \n",
    "            axes[0].set_title(f'Step 9a  {etype}: Input Z-Score', fontweight='bold')\n",
    "            axes[1].set_title(f'Step 9b  {etype}: {plot_title_suffix}',  fontweight='bold')\n",
    "            plt.suptitle(f'{etype}  (n={n_events} events)', y=1.02)\n",
    "            plt.tight_layout()\n",
    "            plt.show()\n",
    "        except Exception as e:\n",
    "            print(f'Error processing {etype}: {e}')\n",
    "    \n",
    "    display(ui)\n",
    "\n",
    "# Widgets\n",
    "default_min, default_max = config.baseline_window if hasattr(config, 'baseline_window') else (-4.0, -2.0)\n",
    "\n",
    "baseline_slider = widgets.FloatRangeSlider(\n",
    "    value=[default_min, default_max], \n",
    "    min=-TIME_BEFORE,\n",
    "    max=TIME_AFTER,\n",
    "    step=0.1,\n",
    "    description='Baseline (s):',\n",
    "    continuous_update=False,\n",
    "    layout=widgets.Layout(width='50%')\n",
    ")\n",
    "\n",
    "chk_apply = widgets.Checkbox(\n",
    "    value=True,\n",
    "    description='Apply Baseline Subtraction',\n",
    "    indent=False,\n",
    "    layout=widgets.Layout(width='auto')\n",
    ")\n",
    "\n",
    "ui = widgets.HBox([baseline_slider, chk_apply])\n",
    "\n",
    "def on_change(change):\n",
    "    if change['name'] == 'value':\n",
    "        # Pass slider tuple and checkbox bool\n",
    "        plot_step9(baseline_slider.value[0], baseline_slider.value[1], chk_apply.value)\n",
    "\n",
    "baseline_slider.observe(on_change, names='value')\n",
    "chk_apply.observe(on_change, names='value')\n",
    "\n",
    "# Initial Plot\n",
    "plot_step9(default_min, default_max, True)\n"
]

# STEP 10 CODE (Cell 28)
step10_code = [
    "for etype, centered in centered_events.items():\n",
    "    pivot = centered.pivot_table(index='Time', columns='Event', values='Data')\n",
    "    t    = pivot.index.values\n",
    "    mean = pivot.mean(axis=1).values\n",
    "    n    = pivot.shape[1]\n",
    "    ci   = pivot.sem(axis=1).values * scipy_stats.t.ppf(0.975, df=n-1) if n > 1 else pivot.sem(axis=1).values\n",
    "\n",
    "    fig, ax = plt.subplots(figsize=(10, 4))\n",
    "    for col in pivot.columns:\n",
    "        ax.plot(t, pivot[col].values, lw=0.4, alpha=0.2, color=colors.get(etype, 'gray'))\n",
    "    ax.fill_between(t, mean-ci, mean+ci, alpha=0.3, color=colors.get(etype, 'gray'))\n",
    "    ax.plot(t, mean, lw=2, color=colors.get(etype, 'gray'), label=f'Mean  95% CI  (n={n})')\n",
    "    ax.axvline(0, color='red', lw=1.5, ls='--', label='Event onset')\n",
    "    \n",
    "    # Conditional Baseline visualization\n",
    "    apply_base = getattr(config, 'apply_baseline', True)\n",
    "    ylabel_text = 'Z-Score (baseline-subtracted)' if apply_base else 'Z-Score (raw)'\n",
    "    \n",
    "    if apply_base:\n",
    "        ax.axvspan(config.baseline_window[0], config.baseline_window[1], alpha=0.12, color='blue',  label='Baseline')\n",
    "\n",
    "    ax.axvspan(config.response_window[0], config.response_window[1], alpha=0.12, color='green', label='Response')\n",
    "    ax.axhline(0, color='k', lw=0.5, ls=':')\n",
    "    ax.set_title(f'Step 10  PSTH: {etype}', fontweight='bold')\n",
    "    ax.set_xlabel('Time relative to event (s)')\n",
    "    ax.set_ylabel(ylabel_text)\n",
    "    ax.legend()\n",
    "    plt.tight_layout()\n",
    "    plt.show()\n",
    "    \n",
    "    resp_mask = (t >= config.response_window[0]) & (t <= config.response_window[1])\n",
    "    if len(mean[resp_mask]) > 0:\n",
    "        print(f'{etype}: peak = {mean[resp_mask].max():.4f}  |  AUC  {np.trapezoid(mean[resp_mask], t[resp_mask]):.4f}')\n"
]


# --- FIND AND REPLACE ---
changes = 0

for cell in nb['cells']:
    source_txt = "".join(cell.get('source', []))
    
    # Identify Step 9 (Cell 27-ish)
    if "Step 9" in source_txt and "Baseline" in source_txt and "def plot_step" in source_txt:
        print("Found Step 9 cell. Replacing...")
        cell['source'] = step9_code
        changes += 1
        
    # Identify Step 10 (Cell 28-ish)
    if "Step 10" in source_txt and "PSTH" in source_txt and "pivot.mean" in source_txt:
        print("Found Step 10 cell. Replacing...")
        cell['source'] = step10_code
        changes += 1

if changes > 0:
    print(f"Saving notebook with {changes} cell updates...")
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
else:
    print("Could not find target cells to patch!")
