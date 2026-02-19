import json
import os

NOTEBOOK_PATH = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\lever-doric-psth.ipynb'

def create_hampel_cell():
    source = [
        "## Artifact Detection and Filtering\n",
        "# Applies Hampel filter to remove artifacts from Isosbestic and GrabDA signals.\n",
        "# This step processes the raw data loaded in the previous step.\n",
        "\n",
        "import numpy as np\n",
        "import pandas as pd\n",
        "import matplotlib.pyplot as plt\n",
        "\n",
        "def hampel_filter_for_dataframe(df, column_name='Data', window_size=10, n_sigmas=3):\n",
        "    \"\"\"\n",
        "    Apply Hampel filter to a specific column in a DataFrame using a rolling window.\n",
        "    \"\"\"\n",
        "    # Ensure dataframe is not just a view/copy slice warning issue\n",
        "    df = df.copy().reset_index(drop=True)\n",
        "    series = df[column_name]\n",
        "    \n",
        "    # Calculate rolling median\n",
        "    k = 1.4826\n",
        "    rolling_median = series.rolling(window=2*window_size + 1, center=True).median()\n",
        "    \n",
        "    # Calculate rolling MAD\n",
        "    # Efficient approach using pandas rolling aggregation with custom function\n",
        "    # Note: For very large datasets, consider optimized/vectorized approaches.\n",
        "    rolling_mad = k * series.rolling(window=2*window_size + 1, center=True).apply(\n",
        "        lambda x: np.median(np.abs(x - np.median(x))), raw=True\n",
        "    )\n",
        "    \n",
        "    diff = np.abs(series - rolling_median)\n",
        "    threshold = n_sigmas * rolling_mad\n",
        "    outlier_indices = diff > threshold\n",
        "    \n",
        "    # Replace outliers with rolling median\n",
        "    df.loc[outlier_indices, column_name] = rolling_median[outlier_indices]\n",
        "    \n",
        "    return df, outlier_indices\n",
        "\n",
        "try:\n",
        "    # Parameters for Hampel Filter\n",
        "    window_size = 10\n",
        "    n_sigmas = 3\n",
        "\n",
        "    # Process Isosbestic Data\n",
        "    if 'isos_df' in globals() and isos_df is not None and not isos_df.empty:\n",
        "        print(\"Processing Isosbestic Data...\")\n",
        "        isos_df_filtered, isos_outliers = hampel_filter_for_dataframe(isos_df, window_size=window_size, n_sigmas=n_sigmas)\n",
        "        n_outliers = isos_outliers.sum()\n",
        "        print(f\"Isosbestic: {n_outliers} outliers replaced.\")\n",
        "        \n",
        "        # Visualization\n",
        "        plt.figure(figsize=(12, 5))\n",
        "        plt.plot(isos_df['Time'], isos_df['Data'], label='Original', color='lightgray', alpha=0.7)\n",
        "        plt.plot(isos_df_filtered['Time'], isos_df_filtered['Data'], label='Filtered', color='blue', linewidth=1)\n",
        "        if n_outliers > 0:\n",
        "            plt.scatter(isos_df.loc[isos_outliers, 'Time'], isos_df.loc[isos_outliers, 'Data'], \n",
        "                       color='red', s=15, label='Outliers', zorder=5)\n",
        "        plt.title('Hampel Filter - Isosbestic')\n",
        "        plt.legend()\n",
        "        plt.show()\n",
        "        \n",
        "        # Update the main dataframe variable to use filtered data for subsequent steps?\n",
        "        # Uncomment if you want to use filtered data downstream:\n",
        "        isos_df = isos_df_filtered\n",
        "\n",
        "    # Process GrabDA Data\n",
        "    if 'grabda_df' in globals() and grabda_df is not None and not grabda_df.empty:\n",
        "        print(\"Processing GrabDA Data...\")\n",
        "        grabda_df_filtered, grabda_outliers = hampel_filter_for_dataframe(grabda_df, window_size=window_size, n_sigmas=n_sigmas)\n",
        "        n_outliers = grabda_outliers.sum()\n",
        "        print(f\"GrabDA: {n_outliers} outliers replaced.\")\n",
        "        \n",
        "        # Visualization\n",
        "        plt.figure(figsize=(12, 5))\n",
        "        plt.plot(grabda_df['Time'], grabda_df['Data'], label='Original', color='lightgray', alpha=0.7)\n",
        "        plt.plot(grabda_df_filtered['Time'], grabda_df_filtered['Data'], label='Filtered', color='green', linewidth=1)\n",
        "        if n_outliers > 0:\n",
        "            plt.scatter(grabda_df.loc[grabda_outliers, 'Time'], grabda_df.loc[grabda_outliers, 'Data'], \n",
        "                       color='red', s=15, label='Outliers', zorder=5)\n",
        "        plt.title('Hampel Filter - GrabDA')\n",
        "        plt.legend()\n",
        "        plt.show()\n",
        "        \n",
        "        # Update the main dataframe variable to use filtered data for subsequent steps?\n",
        "        # Uncomment if you want to use filtered data downstream:\n",
        "        grabda_df = grabda_df_filtered\n",
        "\n",
        "except NameError:\n",
        "    print(\"Dataframes isos_df or grabda_df not defined. Please load data first.\")\n"
    ]
    
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source
    }

if not os.path.exists(NOTEBOOK_PATH):
    print(f"Error: Notebook not found at {NOTEBOOK_PATH}")
    exit(1)

try:
    with open(NOTEBOOK_PATH, 'r') as f:
        nb = json.load(f)

    # Check for existing Hampel cell
    exists = False
    for cell in nb['cells']:
        source_code = ''.join(cell.get('source', []))
        if 'hampel_filter_for_dataframe' in source_code:
            exists = True
            break
            
    if exists:
        print("Hampel filter cell already exists. Skipping insertion.")
    else:
        new_cell = create_hampel_cell()
        nb['cells'].insert(4, new_cell)
        
        with open(NOTEBOOK_PATH, 'w') as f:
            json.dump(nb, f, indent=1)
        print("Successfully inserted Hampel filter cell at index 4.")

except Exception as e:
    print(f"An error occurred: {e}")
