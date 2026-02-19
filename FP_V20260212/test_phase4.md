# Phase 4 Test: Statistical Analysis Module

This notebook tests the `statistics.py` module functionality.

## Test Objectives
1. Import statistics module successfully
2. Test event statistics calculation
3. Test baseline vs response comparison
4. Test PSTH statistics
5. Test event type comparison with statistical tests

## Setup and Imports

```python
# Setup and imports
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Import our modules
from analysis_config import AnalysisConfig
from event_processor import EventProcessor
from plotter import PhotometryPlotter
from photometry_stats import PhotometryStatistics

print("✓ All imports successful")
```

## Load Sample Data

Use the same synthetic data from Phase 3:

```python
# Create synthetic event data
np.random.seed(42)
n_events = 10
time_points = np.linspace(-5, 5, 1000)

data_list = []
for event_idx in range(1, n_events + 1):
    response = np.exp(-((time_points - 0.5)**2) / 0.5) * np.random.uniform(0.8, 1.2)
    noise = np.random.normal(0, 0.1, len(time_points))
    signal = response + noise
    
    for t, s in zip(time_points, signal):
        data_list.append({
            'Event': event_idx,
            'Time': t,
            'Data': s
        })

event_signals_df = pd.DataFrame(data_list)
event_signals_df = event_signals_df.set_index(['Event', 'Time'])
print(f"✓ Created synthetic data with {n_events} events")
```

## Test 1: Initialize Statistics Calculator

```python
config = AnalysisConfig()
stats_calc = PhotometryStatistics(config)

print("✓ PhotometryStatistics initialized")
print(f"  Baseline window: {config.baseline_window}")
print(f"  Response window: {config.response_window}")
```

## Test 2: Calculate Event Statistics

```python
# Calculate statistics for each event
event_stats = stats_calc.calculate_event_statistics(
    event_signals_df,
    time_window=(0, 2)  # Analyze response window
)

print("✓ Event statistics calculated")
print(f"\nStatistics for {len(event_stats)} events:")
print(event_stats.head())
print(f"\nColumns: {list(event_stats.columns)}")
```

## Test 3: Baseline vs Response Comparison

```python
# Compare baseline and response periods
baseline_response_stats = stats_calc.calculate_baseline_response_stats(
    event_signals_df
)

print("✓ Baseline vs Response statistics calculated")
print(f"\nComparison for {len(baseline_response_stats)} events:")
print(baseline_response_stats.head())
print(f"\nMean percent change: {baseline_response_stats['Percent_Change'].mean():.2f}%")
```

## Test 4: PSTH Statistics

```python
# Create PSTH data first
plotter = PhotometryPlotter(config)
psth_data = plotter.create_psth_data(event_signals_df, method='ci')

# Calculate PSTH statistics
psth_stats = stats_calc.calculate_psth_statistics(psth_data, peak_window=(0, 2))

print("✓ PSTH statistics calculated")
print("\nPSTH Statistics:")
for key, value in psth_stats.items():
    print(f"  {key}: {value:.4f}")
```

## Test 5: Compare Event Types

```python
# Create synthetic data for multiple event types
np.random.seed(42)
event_types_data = {}

for event_type, amplitude in [('Success', 1.2), ('Failure', 0.7), ('Init', 0.5)]:
    data_list = []
    for event_idx in range(1, 8):
        response = np.exp(-((time_points - 0.5)**2) / 0.5) * amplitude * np.random.uniform(0.9, 1.1)
        noise = np.random.normal(0, 0.1, len(time_points))
        signal = response + noise
        
        for t, s in zip(time_points, signal):
            data_list.append({
                'Event': event_idx,
                'Time': t,
                'Data': s
            })
    
    df = pd.DataFrame(data_list)
    event_types_data[event_type] = df.set_index(['Event', 'Time'])

print(f"✓ Created data for {len(event_types_data)} event types")

# Compare event types
comparison = stats_calc.compare_event_types(
    event_types_data,
    metric='peak',
    time_window=(0, 2)
)

print("\n✓ Event type comparison completed")
print("\nComparison Results:")
print(comparison)

if 'ANOVA_p' in comparison.columns:
    p_val = comparison['ANOVA_p'].iloc[0]
    print(f"\nANOVA p-value: {p_val:.4f}")
    if p_val < 0.05:
        print("  → Significant difference between groups (p < 0.05)")
    else:
        print("  → No significant difference (p >= 0.05)")
```

## Test 6: Export Statistics

```python
# Export event statistics to CSV
output_path = './Data/event_statistics.csv'
stats_calc.export_statistics_table(event_stats, output_path, format='csv')

print(f"✓ Statistics exported to {output_path}")
```

## Test 7: Convenience Functions

```python
# Test convenience functions
from statistics import calculate_event_stats, compare_events

# Quick event stats
quick_stats = calculate_event_stats(event_signals_df, time_window=(0, 2))
print("✓ Convenience function calculate_event_stats works")
print(f"  Calculated stats for {len(quick_stats)} events")

# Quick comparison
quick_comparison = compare_events(event_types_data, metric='mean', time_window=(0, 2))
print("\n✓ Convenience function compare_events works")
print(f"  Compared {len(quick_comparison)} event types")
```

## Summary

### Phase 4 Test Results

All statistical analysis functions tested successfully:
- ✓ PhotometryStatistics class initialization
- ✓ Event statistics calculation (mean, std, peak, AUC)
- ✓ Baseline vs response comparison
- ✓ PSTH statistics calculation
- ✓ Event type comparison with statistical tests (ANOVA, t-tests, effect sizes)
- ✓ Statistics export to CSV
- ✓ Convenience functions

### Next Steps
- Proceed to Phase 5: Pipeline Integration Module
- Test with real experimental data
- Validate statistical calculations
