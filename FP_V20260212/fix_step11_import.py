import json
import plotter

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

# 1. Add import to first code cell
first_code_cell = next(cell for cell in nb['cells'] if cell['cell_type'] == 'code')
if "import plotter as plotter_module" not in "".join(first_code_cell['source']):
    print("Adding 'import plotter as plotter_module' to Setup cell...")
    first_code_cell['source'].insert(0, "import plotter as plotter_module\n")

# 2. Update Step 11 cell
step11_cell = nb['cells'][-1]
source = "".join(step11_cell['source'])

if "plotter_module.PhotometryPlotter" in source:
    # Ensure the cell re-imports it just in case user didn't run top cell
    new_source = [
        "# %% [markdown]\n",
        "# ## Step 11 — Heatmap Generation\n",
        "# \n",
        "# Generate and export heatmaps for each event type.\n",
        "\n",
        "# %% [code]\n",
        "import plotter as plotter_module\n",  # Added local import
        "from importlib import reload\n",
        "reload(plotter_module)\n", # Reload to ensure fresh code
        "\n",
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
    nb['cells'][-1]['source'] = new_source
    print("Updated Step 11 cell with local import and reload.")

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

print("Notebook patched successfully.")
