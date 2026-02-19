import json
import os

# --- 1. Append function to performance_utils.py ---
utils_path = 'performance_utils.py'
# Using a raw string with proper indentation for the triple-quoted docstring
new_function = r'''

def plot_motion_diagnostics(time_arr, grabda_arr, isos_arr, fs, window_s=20.0, step_s=1.0):
    """
    Generates diagnostic plots for motion correction (scatter, regression, rolling corr).
    Adapted from user-provided diagnostic script.
    
    Args:
        time_arr: Time vector (numpy array)
        grabda_arr: GrabDA signal (numpy array)
        isos_arr: Isosbestic signal (numpy array)
        fs: Sampling rate (Hz)
        window_s: Rolling window in seconds
        step_s: Rolling step in seconds
    """
    import numpy as np
    import matplotlib.pyplot as plt
    try:
        from dataclasses import dataclass
    except ImportError:
        pass # dataclass not strictly needed if we just return tuple/dict, but used in internal helper

    # Helper: Rolling correlation
    def rolling_correlation(t, x, y, fs, window_s, step_s):
        n = len(t)
        win = int(round(window_s * fs))
        step = int(round(step_s * fs))
        if win < 5: win = 5
        if step < 1: step = 1
        
        centers = []
        rs = []
        valid = np.isfinite(x) & np.isfinite(y) & np.isfinite(t)
        
        for start in range(0, n - win + 1, step):
            end = start + win
            idx = valid[start:end]
            if np.sum(idx) < max(10, win // 5):
                continue
            
            xx = x[start:end][idx]
            yy = y[start:end][idx]
            
            if np.std(xx) < 1e-12 or np.std(yy) < 1e-12:
                r = np.nan
            else:
                r = float(np.corrcoef(xx, yy)[0, 1])
                
            centers.append(t[start:end][idx].mean())
            rs.append(r)
            
        return np.array(centers), np.array(rs)

    # 1. Overall stats
    m = np.isfinite(grabda_arr) & np.isfinite(isos_arr)
    if np.sum(m) > 10:
        overall_r = np.corrcoef(grabda_arr[m], isos_arr[m])[0, 1]
    else:
        overall_r = np.nan
        
    # Regression
    if np.sum(m) > 10:
        A = np.vstack([isos_arr[m], np.ones(np.sum(m))]).T
        a, b = np.linalg.lstsq(A, grabda_arr[m], rcond=None)[0]
    else:
        a, b = np.nan, np.nan

    # Rolling corr
    t_center, r_vals = rolling_correlation(time_arr, grabda_arr, isos_arr, fs, window_s, step_s)

    # --- Plotting ---
    fig = plt.figure(figsize=(13, 10))
    fig.suptitle(f"Motion Correction Diagnostics\nfs={fs:.1f}Hz | Overall r={overall_r:.4f} | Slope a={a:.4f}", fontweight='bold')

    # A) Raw Traces
    ax1 = plt.subplot(3, 1, 1)
    ax1.plot(time_arr, grabda_arr, label='GrabDA', color='green', lw=0.8)
    ax1.plot(time_arr, isos_arr, label='Isosbestic', color='purple', lw=0.8)
    ax1.set_ylabel("Fluorescence")
    ax1.set_title("1. Raw Traces Overlay")
    ax1.legend(loc="upper right")
    
    # B) Scatter
    ax2 = plt.subplot(3, 2, 3)
    # Downsample visualization if needed
    idx = np.where(m)[0]
    if len(idx) > 50000:
        sel = np.linspace(0, len(idx)-1, 50000).astype(int)
        idx = idx[sel]
    
    ax2.scatter(isos_arr[idx], grabda_arr[idx], s=2, alpha=0.1, color='gray')
    ax2.set_xlabel("Isosbestic")
    ax2.set_ylabel("GrabDA")
    ax2.set_title("2. Scatter: Isos vs GrabDA")
    
    if np.isfinite(a) and np.isfinite(b):
        x_min, x_max = np.nanmin(isos_arr[idx]), np.nanmax(isos_arr[idx])
        x_line = np.linspace(x_min, x_max, 100)
        y_line = a * x_line + b
        ax2.plot(x_line, y_line, 'r-', lw=1.5, label=f'Fit: y={a:.2f}x+{b:.2f}')
        ax2.legend()

    # C) Rolling Correlation
    ax3 = plt.subplot(3, 2, 4)
    ax3.plot(t_center, r_vals, color='tab:blue', lw=1)
    ax3.axhline(0, color='black', lw=0.5)
    ax3.set_ylim(-1.1, 1.1)
    ax3.set_xlabel("Time (s)")
    ax3.set_ylabel("Correlation (r)")
    ax3.set_title(f"3. Rolling Correlation (win={window_s}s)")

    # D) Histogram of Correlation
    ax4 = plt.subplot(3, 1, 3)
    valid_r = r_vals[np.isfinite(r_vals)]
    if len(valid_r) > 0:
        ax4.hist(valid_r, bins=50, color='teal', alpha=0.7)
    ax4.set_xlabel("Correlation Coefficient (r)")
    ax4.set_ylabel("Count")
    ax4.set_title("4. Distribution of Rolling Correlations")
    ax4.axvline(overall_r, color='red', linestyle='--', label=f'Overall r={overall_r:.2f}')
    ax4.legend()

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()    
'''

with open(utils_path, 'r', encoding='utf-8') as f:
    content = f.read()

if "def plot_motion_diagnostics" not in content:
    with open(utils_path, 'a', encoding='utf-8') as f:
        f.write(new_function)
    print(f"Appended plot_motion_diagnostics to {utils_path}")
else:
    print(f"Function plot_motion_diagnostics already exists in {utils_path}")


# --- 2. Update notebook ---
nb_path = 'FP_steps.ipynb'
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Find Step 2 cell
step2_idx = -1
for i, cell in enumerate(nb['cells']):
    src = ''.join(cell.get('source', []))
    # Look for the markdown header or code content
    if "Step 2" in src and "Isosbestic Regression" in src:
         # Often code is in the NEXT cell, search forward a bit
         if i+1 < len(nb['cells']) and nb['cells'][i+1]['cell_type'] == 'code':
             step2_idx = i+1
             break
    
    # Fallback: identify by unique code
    if "np.linalg.lstsq(X, grabda_arr" in src and cell['cell_type'] == 'code':
        step2_idx = i
        break

if step2_idx != -1:
    # Target insertion point: After Step 2 and after any correlation cell
    target_idx = step2_idx + 1
    
    # Check if next cell is the simple correlation one (Step 86)
    if target_idx < len(nb['cells']):
        next_src = ''.join(nb['cells'][target_idx].get('source', []))
        if "np.corrcoef(grabda_arr, isos_arr)" in next_src:
            target_idx += 1

    # Check if Diagnostic cell already exists
    exists = False
    if target_idx < len(nb['cells']):
        curr_src = ''.join(nb['cells'][target_idx].get('source', []))
        if "plot_motion_diagnostics" in curr_src:
            exists = True
            print("Diagnostic cell already exists.")

    if not exists:
        new_cell = {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from performance_utils import plot_motion_diagnostics\n",
                "\n",
                "# Step 2.1: Advanced Motion Correction Diagnostics\n",
                "# Using data prepared in Step 2: grabda_arr, isos_arr, time_arr\n",
                "\n",
                "fs_est = 1.0 / np.median(np.diff(time_arr))\n",
                "plot_motion_diagnostics(time_arr, grabda_arr, isos_arr, fs=fs_est, window_s=20.0, step_s=1.0)"
            ]
        }
        nb['cells'].insert(target_idx, new_cell)
        
        with open(nb_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
        print("Notebook saved with Step 2.1 diagnostic cell.")
else:
    print("Step 2 cell not found!")
