import json
import os

nb_path = 'e:/fiberphotometry/data/Projects/doric_fiberphotometry/FP_V20260212/FP_steps.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Patch Step 6 (Bleaching Correction)
for cell in nb['cells']:
    if cell['cell_type'] == 'code' and 'Applying double exponential detrending...' in ''.join(cell['source']):
        source = cell['source']
        new_source = []
        for line in source:
            if "state['grabda_detrended']['Data'] = detrend_signal(g_in['Data'].values, method='exp')" in line:
                new_source.append("    results_g = detrend_signal(g_in['Data'].values, method='exp', return_trend=True)\n")
                new_source.append("    state['grabda_detrended']['Data'], trend_g = results_g\n")
            elif "state['isos_detrended']['Data']   = detrend_signal(i_in['Data'].values, method='exp')" in line:
                new_source.append("    results_i = detrend_signal(i_in['Data'].values, method='exp', return_trend=True)\n")
                new_source.append("    state['isos_detrended']['Data'], trend_i = results_i\n")
            elif "axes[0].plot(g_in['Time'], g_in['Data'], lw=0.8, color='lightgreen', label='Input')" in line:
                new_source.append(line)
                new_source.append("    axes[0].plot(g_in['Time'], trend_g, lw=1.5, color='red', ls='--', label='Trend Fit')\n")
            elif "axes[1].plot(i_in['Time'], i_in['Data'], lw=0.8, color='plum', label='Input')" in line:
                new_source.append(line)
                new_source.append("    axes[1].plot(i_in['Time'], trend_i, lw=1.5, color='red', ls='--', label='Trend Fit')\n")
            else:
                new_source.append(line)
        cell['source'] = new_source

# Patch Step 11 (Interactive Trial Viewer)
for cell in nb['cells']:
    if cell['cell_type'] == 'code' and 'TrialViewer(all_events_dict,' in ''.join(cell['source']):
        source = cell['source']
        new_source = []
        for line in source:
            if 'time_before=config.time_before' in line:
                line = line.replace('time_before=config.time_before', 'time_before=config.psth_time_before')
            if 'time_after=config.time_after' in line:
                line = line.replace('time_after=config.time_after', 'time_after=config.psth_time_after')
            new_source.append(line)
        cell['source'] = new_source

with open(nb_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print("✓ Updated Step 6 and Step 11 in FP_steps.ipynb")
