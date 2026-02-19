# Found Step 10 Header: ## Step 10 — PSTH Generation

# --- CODE CELL CONTENT ---
for etype, centered in centered_events.items():
    pivot = centered.pivot_table(index='Time', columns='Event', values='Data')
    t    = pivot.index.values
    mean = pivot.mean(axis=1).values
    n    = pivot.shape[1]
    ci   = pivot.sem(axis=1).values * scipy_stats.t.ppf(0.975, df=n-1) if n > 1 else pivot.sem(axis=1).values

    fig, ax = plt.subplots(figsize=(10, 4))
    for col in pivot.columns:
        ax.plot(t, pivot[col].values, lw=0.4, alpha=0.2, color=colors.get(etype, 'gray'))
    ax.fill_between(t, mean-ci, mean+ci, alpha=0.3, color=colors.get(etype, 'gray'))
    ax.plot(t, mean, lw=2, color=colors.get(etype, 'gray'), label=f'Mean  95% CI  (n={n})')
    ax.axvline(0, color='red', lw=1.5, ls='--', label='Event onset')
    
    # Conditional Baseline visualization
    apply_base = getattr(config, 'apply_baseline', True)
    ylabel_text = 'Z-Score (baseline-subtracted)' if apply_base else 'Z-Score (raw)'
    
    if apply_base:
        ax.axvspan(config.baseline_window[0], config.baseline_window[1], alpha=0.12, color='blue',  label='Baseline')

    ax.axvspan(config.response_window[0], config.response_window[1], alpha=0.12, color='green', label='Response')
    ax.axhline(0, color='k', lw=0.5, ls=':')
    ax.set_title(f'Step 10  PSTH: {etype}', fontweight='bold')
    ax.set_xlabel('Time relative to event (s)')
    ax.set_ylabel(ylabel_text)
    ax.legend()
    plt.tight_layout()
    # Export Plot
    if file_selector.file_name:
        fname = os.path.splitext(file_selector.file_name)[0]
        save_path = os.path.join('./results', f'{fname}_PSTH_{etype}.svg')
        plt.savefig(save_path, format='svg')
        print(f'Saved plot to {save_path}')
    plt.show()
    
    resp_mask = (t >= config.response_window[0]) & (t <= config.response_window[1])
    if len(mean[resp_mask]) > 0:
        print(f'{etype}: peak = {mean[resp_mask].max():.4f}  |  AUC  {np.trapezoid(mean[resp_mask], t[resp_mask]):.4f}')

# --- END CODE CELL ---
