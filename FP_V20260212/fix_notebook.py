import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open('FP_steps.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

extraction_code = """
# EXTRACT EVENT SIGNALS
import scipy.stats as scipy_stats
from event_processor import EventProcessor

print("Extracting event signals...")
processor  = EventProcessor(config)
all_events = {}
for etype in events_df['Type'].unique():
    try:
        signals = processor.extract_event_signals(
            signal_df, events_df, event_type=etype,
            time_before=TIME_BEFORE, time_after=TIME_AFTER)
        all_events[etype] = signals
    except ValueError as e:
        print(f'Warning {etype}: {e}')

for etype, signals in all_events.items():
    fig, ax = plt.subplots(figsize=(10, 4))
    for ev_num in signals['Event'].unique():
        ev = signals[signals['Event'] == ev_num]
        ax.plot(ev['Time'], ev['Data'], lw=0.6, alpha=0.4, color=colors.get(etype, 'gray'))
    ax.axvline(0, color='red', lw=1.5, ls='--')
    ax.axvspan(config.baseline_window[0], config.baseline_window[1], alpha=0.15, color='blue',  label='Baseline')
    ax.axvspan(config.response_window[0], config.response_window[1], alpha=0.15, color='green', label='Response')
    ax.set_title(f'Step 10 — {etype}: raw extracted traces (n={signals["Event"].nunique()})', fontweight='bold')
    ax.set_xlabel('Time relative to event (s)')
    ax.set_ylabel('Z-Score (σ)')
    ax.legend()
    plt.tight_layout()
    plt.show()

print('✓ Extraction complete. Data is in `all_events`.')
"""

modified = False
for i, cell in enumerate(nb['cells']):
    source_code = ''.join(cell.get('source', []))
    
    if 'EVENTS_PATH =' in source_code and 'events_df = pd.read_csv' in source_code:
        if 'EventProcessor' not in source_code:
            nb['cells'][i]['source'] = cell['source'] + [line + "\n" for line in ("\n" + extraction_code).split('\n')]
            print('Added extraction code to Step 10.')
            modified = True
            
    if 'from trial_viewer import TrialViewer' in source_code and 'event_signals' in source_code:
        new_source = []
        for line in cell['source']:
            if 'all_events_dict = event_signals' in line:
                new_source.append('all_events_dict = all_events\n')
            else:
                new_source.append(line)
        nb['cells'][i]['source'] = new_source
        print('Fixed TrialViewer in Step 11.')
        modified = True

if modified:
    with open('FP_steps.ipynb', 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
    print('Notebook updated successfully.')
else:
    print('No modifications made.')
