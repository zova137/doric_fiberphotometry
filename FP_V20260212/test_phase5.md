# Phase 5 Test: Pipeline Integration

This guide demonstrates how to use the `PhotometryPipeline` class for complete analysis workflows.

## Quick Start Example

```python
from photometry_pipeline import PhotometryPipeline
from analysis_config import AnalysisConfig
import pandas as pd

# Load your data
signal_df = pd.read_csv('your_signal_data.csv')
events_df = pd.read_csv('classified_events_df.csv')

# Create pipeline with custom config
config = AnalysisConfig(
    y_min=-3,
    y_max=5,
    time_before=-5,
    time_after=5
)
pipeline = PhotometryPipeline(config)

# Load data
pipeline.load_data(signal_df, events_df)

# Run complete analysis
results = pipeline.run_full_analysis(
    event_types=['Init', 'Success', 'Failure'],
    output_dir='./Results',
    show_plots=True
)
```

## Step-by-Step Usage

### 1. Initialize Pipeline

```python
from photometry_pipeline import PhotometryPipeline

# With default config
pipeline = PhotometryPipeline()

# Or with custom config
from analysis_config import AnalysisConfig
config = AnalysisConfig(y_min=-2, y_max=4)
pipeline = PhotometryPipeline(config)
```

### 2. Load Data

```python
# Load your photometry signal and events data
pipeline.load_data(signal_df, events_df)
```

### 3. Process Events

```python
# Process all event types
processed = pipeline.process_events()

# Or process specific types
processed = pipeline.process_events(
    event_types=['Success', 'Failure'],
    time_before=5,
    time_after=5
)
```

### 4. Generate PSTH Data

```python
# Generate PSTH with 95% CI
psth_data = pipeline.generate_psth(method='ci')

# Or with standard deviation
psth_data = pipeline.generate_psth(method='std')
```

### 5. Calculate Statistics

```python
# Calculate statistics for response window
stats = pipeline.calculate_statistics()

# Or for custom time window
stats = pipeline.calculate_statistics(time_window=(0, 2))
```

### 6. Generate Plots

```python
# Generate all plot types
figures = pipeline.plot_all()

# Or specific plot types
figures = pipeline.plot_all(
    plot_types=['psth', 'heatmap'],
    save_dir='./Plots'
)
```

### 7. Compare Event Types

```python
# Compare peak responses
comparison = pipeline.compare_event_types(
    event_types=['Success', 'Failure'],
    metric='peak',
    time_window=(0, 2)
)
print(comparison)
```

### 8. Export Results

```python
# Export all data and statistics
pipeline.export_results('./Results')
```

## Complete Workflow Example

```python
import pandas as pd
from photometry_pipeline import PhotometryPipeline
from analysis_config import AnalysisConfig

# 1. Setup
config = AnalysisConfig(
    y_min=-3,
    y_max=5,
    baseline_window=(-5, -1),
    response_window=(0, 3)
)
pipeline = PhotometryPipeline(config)

# 2. Load data
signal_df = pd.read_csv('normalized_signal_df.csv')
events_df = pd.read_csv('classified_events_df.csv')
pipeline.load_data(signal_df, events_df)

# 3. Process events
pipeline.process_events(event_types=['Init', 'Success', 'Failure'])

# 4. Generate PSTH
pipeline.generate_psth(method='ci')

# 5. Calculate statistics
pipeline.calculate_statistics()

# 6. Generate plots
pipeline.plot_all(
    plot_types=['psth', 'heatmap', 'traces'],
    save_dir='./Analysis_Results/Plots'
)

# 7. Compare event types
comparison = pipeline.compare_event_types(
    event_types=['Success', 'Failure'],
    metric='peak'
)
print("\nEvent Type Comparison:")
print(comparison)

# 8. Export everything
pipeline.export_results('./Analysis_Results/Data')

print("\n✓ Analysis complete!")
```

## Accessing Results

After running the pipeline, you can access results directly:

```python
# Processed event signals
for event_type, data in pipeline.processed_events.items():
    print(f"{event_type}: {len(data)} data points")

# PSTH data
for event_type, psth in pipeline.psth_data.items():
    print(f"{event_type} PSTH: {len(psth)} time points")

# Statistics
for event_type, stats in pipeline.statistics.items():
    print(f"{event_type} statistics:")
    print(stats.head())
```

## One-Line Analysis

For quick analysis, use the `run_full_analysis()` method:

```python
results = pipeline.run_full_analysis(
    event_types=['Success', 'Failure'],
    output_dir='./Quick_Analysis',
    show_plots=True
)

# Access results
processed_events = results['processed_events']
psth_data = results['psth_data']
statistics = results['statistics']
figures = results['figures']
```

## Benefits

- **Simple API**: One class handles entire workflow
- **Flexible**: Run complete pipeline or individual steps
- **Organized**: All results stored in pipeline object
- **Exportable**: Easy export of all data and plots
- **Configurable**: Uses AnalysisConfig for consistency

## Next Steps

- Test with your own data
- Customize plots and statistics
- Integrate into automated workflows
- Compare with original notebook results
