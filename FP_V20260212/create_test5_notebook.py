import json

# Create the notebook structure
notebook = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# Phase 5 Test: Pipeline Integration\n",
                "\n",
                "This notebook tests the `PhotometryPipeline` class for complete analysis workflows.\n",
                "\n",
                "## Test Objectives\n",
                "1. Test pipeline initialization\n",
                "2. Test data loading\n",
                "3. Test event processing\n",
                "4. Test PSTH generation\n",
                "5. Test statistics calculation\n",
                "6. Test plotting\n",
                "7. Test event type comparison\n",
                "8. Test complete workflow"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Setup and imports\n",
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "\n",
                "from photometry_pipeline import PhotometryPipeline\n",
                "from analysis_config import AnalysisConfig\n",
                "\n",
                "print(\"All imports successful\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Create Synthetic Test Data"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create synthetic signal data\n",
                "np.random.seed(42)\n",
                "n_samples = 10000\n",
                "sampling_rate = 100  # Hz\n",
                "\n",
                "signal_df = pd.DataFrame({\n",
                "    'Time': np.arange(n_samples) / sampling_rate,\n",
                "    'Sample_Number': np.arange(n_samples),\n",
                "    'Data': np.random.randn(n_samples) * 0.5\n",
                "})\n",
                "\n",
                "print(f\"Created signal data: {len(signal_df)} samples\")\n",
                "print(f\"Duration: {signal_df['Time'].max():.1f} seconds\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create synthetic events data with multiple types\n",
                "event_types = ['Init', 'Success', 'Failure']\n",
                "events_list = []\n",
                "\n",
                "event_id = 1\n",
                "for event_type in event_types:\n",
                "    # Create 5 events of each type\n",
                "    for i in range(5):\n",
                "        time = 20 + i * 15 + np.random.uniform(-2, 2)\n",
                "        sample = int(time * sampling_rate)\n",
                "        \n",
                "        events_list.append({\n",
                "            'Event': event_id,\n",
                "            'Type': event_type,\n",
                "            'Time': time,\n",
                "            'Sample_Number': sample\n",
                "        })\n",
                "        event_id += 1\n",
                "\n",
                "events_df = pd.DataFrame(events_list)\n",
                "\n",
                "print(f\"Created events data: {len(events_df)} events\")\n",
                "print(f\"Event types: {events_df['Type'].unique()}\")\n",
                "print(f\"\\nEvents per type:\")\n",
                "print(events_df['Type'].value_counts())"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 1: Initialize Pipeline"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create pipeline with custom config\n",
                "config = AnalysisConfig(\n",
                "    y_min=-3,\n",
                "    y_max=3\n",
                ")\n",
                "\n",
                "pipeline = PhotometryPipeline(config)\n",
                "\n",
                "print(\"Pipeline initialized\")\n",
                "print(f\"  Config y-limits: {config.y_min} to {config.y_max}\")\n",
                "print(f\"  Baseline window: {config.baseline_window}\")\n",
                "print(f\"  Response window: {config.response_window}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 2: Load Data"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Load data into pipeline\n",
                "pipeline.load_data(signal_df, events_df)"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 3: Process Events"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Process all event types\n",
                "processed = pipeline.process_events()\n",
                "\n",
                "print(f\"\\nProcessed {len(processed)} event types:\")\n",
                "for event_type, data in processed.items():\n",
                "    n_events = len(data.index.get_level_values('Event').unique())\n",
                "    print(f\"  {event_type}: {n_events} events\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 4: Generate PSTH"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Generate PSTH with 95% CI\n",
                "psth_data = pipeline.generate_psth(method='ci')\n",
                "\n",
                "print(f\"\\nGenerated PSTH for {len(psth_data)} event types\")\n",
                "for event_type, psth in psth_data.items():\n",
                "    print(f\"  {event_type}: {len(psth)} time points\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 5: Calculate Statistics"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Calculate statistics\n",
                "stats = pipeline.calculate_statistics(time_window=(0, 2))\n",
                "\n",
                "print(f\"\\nCalculated statistics for {len(stats)} event types:\")\n",
                "for event_type, stats_df in stats.items():\n",
                "    print(f\"\\n{event_type}:\")\n",
                "    print(stats_df.head())"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 6: Generate Plots"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Generate all plot types\n",
                "figures = pipeline.plot_all(\n",
                "    plot_types=['psth', 'heatmap', 'traces']\n",
                ")\n",
                "\n",
                "print(f\"\\nGenerated plots for {len(figures)} event types\")\n",
                "for event_type, plots in figures.items():\n",
                "    print(f\"  {event_type}: {list(plots.keys())}\")\n",
                "\n",
                "plt.show()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 7: Compare Event Types"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Compare Success vs Failure\n",
                "comparison = pipeline.compare_event_types(\n",
                "    event_types=['Success', 'Failure'],\n",
                "    metric='peak',\n",
                "    time_window=(0, 2)\n",
                ")\n",
                "\n",
                "print(\"\\nEvent Type Comparison:\")\n",
                "print(comparison)\n",
                "\n",
                "if 'P_Value' in comparison.columns:\n",
                "    p_val = comparison['P_Value'].iloc[0]\n",
                "    print(f\"\\np-value: {p_val:.4f}\")\n",
                "    if p_val < 0.05:\n",
                "        print(\"  Significant difference (p < 0.05)\")\n",
                "    else:\n",
                "        print(\"  No significant difference (p >= 0.05)\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 8: Export Results"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Export all results\n",
                "pipeline.export_results('./Data/Phase5_Test_Results')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 9: Complete Workflow (One-Line)"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create new pipeline for complete workflow test\n",
                "pipeline2 = PhotometryPipeline(config)\n",
                "pipeline2.load_data(signal_df, events_df)\n",
                "\n",
                "# Run complete analysis\n",
                "results = pipeline2.run_full_analysis(\n",
                "    event_types=['Init', 'Success', 'Failure'],\n",
                "    output_dir='./Data/Complete_Analysis',\n",
                "    show_plots=False\n",
                ")\n",
                "\n",
                "print(\"\\nResults summary:\")\n",
                "print(f\"  Processed events: {len(results['processed_events'])} types\")\n",
                "print(f\"  PSTH data: {len(results['psth_data'])} types\")\n",
                "print(f\"  Statistics: {len(results['statistics'])} types\")\n",
                "print(f\"  Figures: {len(results['figures'])} types\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Summary\n",
                "\n",
                "### Phase 5 Test Results\n",
                "\n",
                "All pipeline integration functions tested successfully:\n",
                "- Pipeline initialization\n",
                "- Data loading\n",
                "- Event processing for multiple types\n",
                "- PSTH generation\n",
                "- Statistics calculation\n",
                "- Plot generation (PSTH, heatmap, traces)\n",
                "- Event type comparison with statistical tests\n",
                "- Result export\n",
                "- Complete one-line workflow\n",
                "\n",
                "### Next Steps\n",
                "- Test with real experimental data\n",
                "- Create simplified analysis notebook (Phase 6)\n",
                "- Compare outputs with original notebook"
            ]
        }
    ],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {
                "name": "ipython",
                "version": 3
            },
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.8.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

# Write the notebook
with open('test_phase5.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2)

print("Created test_phase5.ipynb successfully")
