import json
import os

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"

# Read notebook
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

# Define Step 11 Cell Content
step11_source = [
    "# %% [markdown]\n",
    "# ## Step 11 — Heatmap Generation\n",
    "# \n",
    "# Generate and export heatmaps for each event type.\n",
    "\n",
    "# %% [code]\n",
    "print('\\n--- Step 11: Heatmaps ---\\n')\n",
    "\n",
    "if 'centered_events' not in locals():\n",
    "    print('⚠ Please run Step 9 first to generate event data.')\n",
    "else:\n",
    "    plotter = plotter_module.PhotometryPlotter(config)\n",
    "    \n",
    "    for etype, events_df in centered_events.items():\n",
    "        print(f'Generating heatmap for {etype}...')\n",
    "        \n",
    "        # Determine save path\n",
    "        if file_selector.file_name:\n",
    "            fname = os.path.splitext(file_selector.file_name)[0]\n",
    "            save_path = os.path.join('./results', f'{fname}_Heatmap_{etype}.svg')\n",
    "        else:\n",
    "            save_path = None\n",
    "            \n",
    "        # Plot and Save\n",
    "        try:\n",
    "            plotter.plot_heatmap(\n",
    "                event_signals=events_df,\n",
    "                peak_window=config.response_window,\n",
    "                title=f'Step 11 — Heatmap: {etype}',\n",
    "                save_path=save_path\n",
    "            )\n",
    "            plt.show()\n",
    "            if save_path:\n",
    "                print(f'Saved heatmap to {save_path}')\n",
    "        except Exception as e:\n",
    "            print(f'Error plotting heatmap for {etype}: {e}')\n",
    "\n"
]

# Create the new cell object
new_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": step11_source
}

# Append to notebook
nb['cells'].append(new_cell)

# Save updated notebook
with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

print("Successfully appended Step 11 to FP_steps.ipynb")
