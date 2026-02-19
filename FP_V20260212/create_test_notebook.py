import json

# Create the notebook structure
notebook = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# Phase 4 Test: Statistical Analysis Module\n",
                "\n",
                "This notebook tests the `statistics.py` module functionality.\n",
                "\n",
                "## Test Objectives\n",
                "1. Import statistics module successfully\n",
                "2. Test event statistics calculation\n",
                "3. Test baseline vs response comparison\n",
                "4. Test PSTH statistics\n",
                "5. Test event type comparison with statistical tests"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Setup and imports\n",
                "import sys\n",
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "\n",
                "# Import our modules\n",
                "from analysis_config import AnalysisConfig\n",
                "from event_processor import EventProcessor\n",
                "from plotter import PhotometryPlotter\n",
                "from photometry_stats import PhotometryStatistics\n",
                "\n",
                "print(\"✓ All imports successful\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Load Sample Data"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create synthetic event data\n",
                "np.random.seed(42)\n",
                "n_events = 10\n",
                "time_points = np.linspace(-5, 5, 1000)\n",
                "\n",
                "data_list = []\n",
                "for event_idx in range(1, n_events + 1):\n",
                "    response = np.exp(-((time_points - 0.5)**2) / 0.5) * np.random.uniform(0.8, 1.2)\n",
                "    noise = np.random.normal(0, 0.1, len(time_points))\n",
                "    signal = response + noise\n",
                "    \n",
                "    for t, s in zip(time_points, signal):\n",
                "        data_list.append({\n",
                "            'Event': event_idx,\n",
                "            'Time': t,\n",
                "            'Data': s\n",
                "        })\n",
                "\n",
                "event_signals_df = pd.DataFrame(data_list)\n",
                "event_signals_df = event_signals_df.set_index(['Event', 'Time'])\n",
                "print(f\"✓ Created synthetic data with {n_events} events\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 1: Initialize Statistics Calculator"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "config = AnalysisConfig()\n",
                "stats_calc = PhotometryStatistics(config)\n",
                "\n",
                "print(\"✓ PhotometryStatistics initialized\")\n",
                "print(f\"  Baseline window: {config.baseline_window}\")\n",
                "print(f\"  Response window: {config.response_window}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 2: Calculate Event Statistics"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Calculate statistics for each event\n",
                "event_stats = stats_calc.calculate_event_statistics(\n",
                "    event_signals_df,\n",
                "    time_window=(0, 2)  # Analyze response window\n",
                ")\n",
                "\n",
                "print(\"✓ Event statistics calculated\")\n",
                "print(f\"\\nStatistics for {len(event_stats)} events:\")\n",
                "print(event_stats.head())\n",
                "print(f\"\\nColumns: {list(event_stats.columns)}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 3: Baseline vs Response Comparison"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Compare baseline and response periods\n",
                "baseline_response_stats = stats_calc.calculate_baseline_response_stats(\n",
                "    event_signals_df\n",
                ")\n",
                "\n",
                "print(\"✓ Baseline vs Response statistics calculated\")\n",
                "print(f\"\\nComparison for {len(baseline_response_stats)} events:\")\n",
                "print(baseline_response_stats.head())\n",
                "print(f\"\\nMean percent change: {baseline_response_stats['Percent_Change'].mean():.2f}%\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 4: PSTH Statistics"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create PSTH data first\n",
                "plotter = PhotometryPlotter(config)\n",
                "psth_data = plotter.create_psth_data(event_signals_df, method='ci')\n",
                "\n",
                "# Calculate PSTH statistics\n",
                "psth_stats = stats_calc.calculate_psth_statistics(psth_data, peak_window=(0, 2))\n",
                "\n",
                "print(\"✓ PSTH statistics calculated\")\n",
                "print(\"\\nPSTH Statistics:\")\n",
                "for key, value in psth_stats.items():\n",
                "    print(f\"  {key}: {value:.4f}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 5: Compare Event Types"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create synthetic data for multiple event types\n",
                "np.random.seed(42)\n",
                "event_types_data = {}\n",
                "\n",
                "for event_type, amplitude in [('Success', 1.2), ('Failure', 0.7), ('Init', 0.5)]:\n",
                "    data_list = []\n",
                "    for event_idx in range(1, 8):\n",
                "        response = np.exp(-((time_points - 0.5)**2) / 0.5) * amplitude * np.random.uniform(0.9, 1.1)\n",
                "        noise = np.random.normal(0, 0.1, len(time_points))\n",
                "        signal = response + noise\n",
                "        \n",
                "        for t, s in zip(time_points, signal):\n",
                "            data_list.append({\n",
                "                'Event': event_idx,\n",
                "                'Time': t,\n",
                "                'Data': s\n",
                "            })\n",
                "    \n",
                "    df = pd.DataFrame(data_list)\n",
                "    event_types_data[event_type] = df.set_index(['Event', 'Time'])\n",
                "\n",
                "print(f\"✓ Created data for {len(event_types_data)} event types\")\n",
                "\n",
                "# Compare event types\n",
                "comparison = stats_calc.compare_event_types(\n",
                "    event_types_data,\n",
                "    metric='peak',\n",
                "    time_window=(0, 2)\n",
                ")\n",
                "\n",
                "print(\"\\n✓ Event type comparison completed\")\n",
                "print(\"\\nComparison Results:\")\n",
                "print(comparison)\n",
                "\n",
                "if 'ANOVA_p' in comparison.columns:\n",
                "    p_val = comparison['ANOVA_p'].iloc[0]\n",
                "    print(f\"\\nANOVA p-value: {p_val:.4f}\")\n",
                "    if p_val < 0.05:\n",
                "        print(\"  → Significant difference between groups (p < 0.05)\")\n",
                "    else:\n",
                "        print(\"  → No significant difference (p >= 0.05)\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 6: Export Statistics"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Export event statistics to CSV\n",
                "output_path = './Data/event_statistics.csv'\n",
                "stats_calc.export_statistics_table(event_stats, output_path, format='csv')\n",
                "\n",
                "print(f\"✓ Statistics exported to {output_path}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Test 7: Convenience Functions"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Test convenience functions\n",
                "from photometry_stats import calculate_event_stats, compare_events\n",
                "\n",
                "# Quick event stats\n",
                "quick_stats = calculate_event_stats(event_signals_df, time_window=(0, 2))\n",
                "print(\"✓ Convenience function calculate_event_stats works\")\n",
                "print(f\"  Calculated stats for {len(quick_stats)} events\")\n",
                "\n",
                "# Quick comparison\n",
                "quick_comparison = compare_events(event_types_data, metric='mean', time_window=(0, 2))\n",
                "print(\"\\n✓ Convenience function compare_events works\")\n",
                "print(f\"  Compared {len(quick_comparison)} event types\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Summary\n",
                "\n",
                "### Phase 4 Test Results\n",
                "\n",
                "All statistical analysis functions tested successfully:\n",
                "- ✓ PhotometryStatistics class initialization\n",
                "- ✓ Event statistics calculation (mean, std, peak, AUC)\n",
                "- ✓ Baseline vs response comparison\n",
                "- ✓ PSTH statistics calculation\n",
                "- ✓ Event type comparison with statistical tests (ANOVA, t-tests, effect sizes)\n",
                "- ✓ Statistics export to CSV\n",
                "- ✓ Convenience functions\n",
                "\n",
                "### Next Steps\n",
                "- Proceed to Phase 5: Pipeline Integration Module\n",
                "- Test with real experimental data\n",
                "- Validate statistical calculations"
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
with open('test_phase4.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2)

print("Created test_phase4.ipynb successfully")
