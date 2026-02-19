
# --- Found in Cell 27 ---
# [MANUAL BASELINE CORRECTION UI]
def plot_step9(b_start, b_end, apply_baseline):
    global centered_events
    # Update config with new baseline window (tuple)
    config.baseline_window = (float(b_start), float(b_end))
    config.apply_baseline = apply_baseline
    
    centered_events = {}
    clear_output(wait=True)
    
    if apply_baseline:
        print(f'Applying Baseline Correction Window: [{config.baseline_window[0]:.2f}, {config.baseline_window[1]:.2f}] s')
    else:
        print('Baseline Correction: OFF (Using raw Z-Scores)')
    
    # Re-process all event types
    for etype, signals in all_events.items():
        try:
            if apply_baseline:
                centered = processor.centralize_signals(signals, baseline_window=config.baseline_window)
                plot_title_suffix = 'AFTER baseline subtraction'
            else:
                # Pass through raw signals, pretending they are 'centered' for downstream compatibility
                centered = signals.copy()
                plot_title_suffix = 'NO baseline subtraction'

            centered_events[etype] = centered
            
            # Plotting
            fig, axes = plt.subplots(1, 2, figsize=(14, 4), sharey=True)
            
            unique_events = signals['Event'].unique()
            n_events = len(unique_events)
            
            for ev_num in unique_events:
                # Left: Original Signal (always raw Z)
                orig_trace = signals[signals['Event']==ev_num]
                axes[0].plot(orig_trace['Time'], orig_trace['Data'], lw=0.6, alpha=0.4, color=colors.get(etype,'gray'))
                
                # Right: Output Signal (Centered OR Raw)
                cent_trace = centered[centered['Event']==ev_num]
                axes[1].plot(cent_trace['Time'], cent_trace['Data'], lw=0.6, alpha=0.4, color=colors.get(etype,'gray'))
            
            for ax in axes:
                ax.axvline(0, color='red', lw=1.5, ls='--', label='Event Onset')
                if apply_baseline:
                    ax.axvspan(config.baseline_window[0], config.baseline_window[1], alpha=0.15, color='blue', label='Baseline Window')
                ax.axvspan(config.response_window[0], config.response_window[1], alpha=0.15, color='green', label='Response Window')
                ax.set_xlabel('Time relative to event (s)')
                ax.set_ylabel('Z-Score')
                
            axes[0].set_title(f'Step 9a  {etype}: Input Z-Score', fontweight='bold')
            axes[1].set_title(f'Step 9b  {etype}: {plot_title_suffix}',  fontweight='bold')
            plt.suptitle(f'{etype}  (n={n_events} events)', y=1.02)
            plt.tight_layout()
            plt.show()
        except Exception as e:
            print(f'Error processing {etype}: {e}')
    
    display(ui)

# Widgets
default_min, default_max = config.baseline_window if hasattr(config, 'baseline_window') else (-4.0, -2.0)

baseline_slider = widgets.FloatRangeSlider(
    value=[default_min, default_max], 
    min=-TIME_BEFORE,
    max=TIME_AFTER,
    step=0.1,
    description='Baseline (s):',
    continuous_update=False,
    layout=widgets.Layout(width='50%')
)

chk_apply = widgets.Checkbox(
    value=True,
    description='Apply Baseline Subtraction',
    indent=False,
    layout=widgets.Layout(width='auto')
)

ui = widgets.HBox([baseline_slider, chk_apply])

def on_change(change):
    if change['name'] == 'value':
        # Pass slider tuple and checkbox bool
        plot_step9(baseline_slider.value[0], baseline_slider.value[1], chk_apply.value)

baseline_slider.observe(on_change, names='value')
chk_apply.observe(on_change, names='value')

# Initial Plot
plot_step9(default_min, default_max, True)

# --- End Cell ---
