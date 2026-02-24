import json

with open('FP_steps.ipynb', 'r', encoding='utf-8') as f:
    notebook = json.load(f)

for cell in notebook['cells']:
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source'])
        
        # Patch cell 9 (Artifact UI)
        if 'artifact_ui.show(state' in source and 'import artifact_ui;' in source:
            if 'save_path=save_path' not in source:
                source = source.replace(
                    "artifact_ui.show(state, plot_window=PLOT_WINDOW, signal_keys=('grabda_down', 'isos_down'))",
                    "import os\nsave_path = None\nif 'file_selector' in globals() and getattr(file_selector, 'file_name', None):\n    fname_export = os.path.splitext(file_selector.file_name)[0]\n    save_path = os.path.join('./results', f'{fname_export}_Step3_ArtifactRemoved.svg')\n\nartifact_ui.show(state, plot_window=PLOT_WINDOW, signal_keys=('grabda_down', 'isos_down'), save_path=save_path)"
                )
                
                # Re-split into lines keeping newlines
                lines = source.split('\n')
                cell['source'] = [line + '\n' for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
                print("Patched artifact_ui Step 3")

        # Patch cell 19 (plot_motion_diagnostics)
        if 'plot_motion_diagnostics(time_arr' in source and 'from performance_utils import plot_motion_diagnostics' in source:
            if 'save_path=save_path' not in source:
                source = source.replace(
                    "plot_motion_diagnostics(time_arr, grabda_arr, isos_arr, fs=fs_est, window_s=20.0, step_s=1.0)",
                    "import os\nsave_path = None\nif 'file_selector' in globals() and getattr(file_selector, 'file_name', None):\n    fname_export = os.path.splitext(file_selector.file_name)[0]\n    save_path = os.path.join('./results', f'{fname_export}_Step7_MotionDiagnostics.svg')\n\nplot_motion_diagnostics(time_arr, grabda_arr, isos_arr, fs=fs_est, window_s=20.0, step_s=1.0, save_path=save_path)"
                )
                
                lines = source.split('\n')
                cell['source'] = [line + '\n' for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
                print("Patched plot_motion_diagnostics Step 7")


with open('FP_steps.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print("Notebook patched.")
