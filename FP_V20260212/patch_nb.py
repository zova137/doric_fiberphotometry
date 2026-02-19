import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('FP_steps.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    src = ''.join(cell.get('source', []))
    if 'artifact_ui' in src:
        print(f"Found artifact cell at index {i}")
        cell['source'] = [
            "from importlib import reload\n"
            "import artifact_ui; reload(artifact_ui)\n"
            "\n"
            "artifact_ui.show(state, plot_window=PLOT_WINDOW)\n"
        ]
        cell['outputs'] = []
        cell['execution_count'] = None
        print("Cell updated")
        break

with open('FP_steps.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)
print("Done")
