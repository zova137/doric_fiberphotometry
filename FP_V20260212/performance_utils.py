"""
Performance optimization utilities for large photometry datasets.

This module provides functions to handle very large datasets efficiently,
including downsampling and faster baseline correction methods.
"""
import pandas as pd
import numpy as np

from typing import Optional, Tuple
import scipy.signal

import scipy.optimize

def detrend_signal(data: np.ndarray, method: str = 'exp', return_trend: bool = False) -> np.ndarray:
    """Detrend signal to remove photobleaching decay.
    
    Args:
        data: Signal data
        method: Detrending method ('exp' for double exponential, 'linear' for linear)
        return_trend: If True, return (detrended, trend) tuple instead of just detrended
        
    Returns:
        Detrended signal (data - trend) or (detrended, trend) tuple
    """
    y = np.asarray(data)
    x = np.arange(len(y))
    
    if method == 'exp':
        # Double exponential decay model: a*exp(-b*x) + c*exp(-d*x) + e
        def double_exp(t, a, b, c, d, e):
            return a * np.exp(-b * t) + c * np.exp(-d * t) + e
        
        # Initial guess
        # a, c: amplitude (starts at max-min)
        # b, d: decay rates (fast and slow)
        # e: baseline offset
        p0 = [
            (y.max() - y.min()) / 2, 1e-4,
            (y.max() - y.min()) / 2, 1e-5,
            y.min()
        ]
        
        try:
            # Constrain decay rates to be positive
            bounds = ([-np.inf, 0, -np.inf, 0, -np.inf], np.inf)
            popt, _ = scipy.optimize.curve_fit(double_exp, x, y, p0=p0, bounds=bounds, maxfev=10000)
            trend = double_exp(x, *popt)
        except RuntimeError:
            print("⚠ Exponential fit failed, falling back to linear detrend")
            detrended = scipy.signal.detrend(y, type='linear')
            trend = y - detrended
            if return_trend:
                return (detrended, trend)
            return detrended
            
    elif method == 'locreg' or method == 'rolling':
        # Simple rolling mean smoothing as trend
        # Window size approx 1/5th of data length
        win = max(int(len(y) / 5), 101)
        if win % 2 == 0: win += 1
        trend = pd.Series(y).rolling(win, center=True, min_periods=1).mean().to_numpy()
        
    else:
        # Default/Linear
        detrended = scipy.signal.detrend(y, type='linear')
        trend = y - detrended
        if return_trend:
            return (detrended, trend)
        return detrended
    
    detrended = y - trend
    if return_trend:
        return (detrended, trend)
    return detrended

def lowpass_filter(data: np.ndarray, fs: float, cutoff: float = 10.0, order: int = 2) -> np.ndarray:
    """Apply a low-pass butterworth filter to the data.

    Args:
        data: Signal data
        fs: Sampling rate in Hz
        cutoff: Cutoff frequency in Hz
        order: Filter order

    Returns:
        Filtered signal
    """
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = scipy.signal.butter(order, normal_cutoff, btype='low', analog=False)
    y = scipy.signal.filtfilt(b, a, data)
    return y



def compute_dff_grabda(grabda, isos, fs, baseline_window=60, percentile=10):
    """
    Computes ΔF/F for GRABDA fiber photometry using isosbestic regression.
    
    This method:
    1. Performs linear regression: grabda ≈ a * isos + b
    2. Corrects for motion/photobleaching artifacts
    3. Applies rolling percentile baseline
    4. Calculates ΔF/F
    
    Parameters:
        grabda : array-like
            GRABDA fluorescence (470 nm)
        isos : array-like
            Isosbestic control channel (405 nm)
        fs : float
            Sampling rate in Hz
        baseline_window : float
            Window (seconds) for rolling baseline calculation
        percentile : float
            Rolling percentile value (10 = common choice)
            
    Returns:
        dff : numpy array
            ΔF/F signal
        f_corrected : numpy array
            Artifact-corrected signal before ΔF/F
        a, b : float
            Regression coefficients used: grabda ≈ a * isos + b
    """
    grabda = np.asarray(grabda)
    isos = np.asarray(isos)

    # 1. Linear regression: grabda ≈ a * isos + b
    X = np.vstack([isos, np.ones_like(isos)]).T
    a, b = np.linalg.lstsq(X, grabda, rcond=None)[0]

    # 2. Compute artifact-corrected fluorescence
    fitted = a * isos + b
    f_corrected = grabda - fitted

    # 3. Rolling baseline using a percentile
    win = int(baseline_window * fs)

    # Use pandas rolling window (fast & easy)
    baseline = pd.Series(f_corrected).rolling(
        win,
        min_periods=1,
        center=True
    ).quantile(percentile / 100.0).to_numpy()

    # 4. ΔF/F calculation
    dff = (f_corrected - baseline) / baseline

    return dff, f_corrected, a, b


def downsample_signal(df: pd.DataFrame, 
                      target_fs: float = 100.0,
                      current_fs: Optional[float] = None) -> pd.DataFrame:
    """Downsample signal data to reduce computational load.
    
    Args:
        df: DataFrame with Time and Data columns
        target_fs: Target sampling rate in Hz
        current_fs: Current sampling rate (auto-detected if None)
        
    Returns:
        Downsampled DataFrame
    """
    if current_fs is None:
        # Estimate current sampling rate
        time_diff = df['Time'].diff().median()
        current_fs = 1.0 / time_diff
    
    downsample_factor = int(current_fs / target_fs)
    
    if downsample_factor <= 1:
        print(f"No downsampling needed (current fs: {current_fs:.1f} Hz)")
        return df
    
    # Downsample by taking every Nth sample
    downsampled = df.iloc[::downsample_factor].copy().reset_index(drop=True)
    
    print(f"✓ Downsampled from {len(df)} to {len(downsampled)} samples")
    print(f"  {current_fs:.1f} Hz → {target_fs:.1f} Hz (factor: {downsample_factor}x)")
    
    return downsampled


def simple_baseline_correction(reference: np.ndarray, 
                               signal: np.ndarray,
                               percentile: float = 10.0) -> np.ndarray:
    """Fast baseline correction using percentile method (no airPLS).
    
    This is much faster than airPLS for large datasets.
    
    Args:
        reference: Isosbestic signal
        signal: GrabDA signal
        percentile: Percentile for baseline estimation (default: 10th percentile)
        
    Returns:
        Baseline-corrected dFF signal
    """
    # Use percentile-based baseline (fast!)
    ref_baseline = np.percentile(reference, percentile)
    sig_baseline = np.percentile(signal, percentile)
    
    # Simple dF/F calculation
    dff = (signal - sig_baseline) / (reference - ref_baseline)
    
    return dff


def rolling_baseline_correction(reference: np.ndarray,
                                signal: np.ndarray,
                                window_size: int = 1000) -> np.ndarray:
    """Fast rolling baseline correction.
    
    Uses rolling percentile instead of airPLS.
    
    Args:
        reference: Isosbestic signal
        signal: GrabDA signal  
        window_size: Window size for rolling baseline
        
    Returns:
        Baseline-corrected dFF signal
    """
    import pandas as pd
    
    # Convert to Series for rolling operations
    ref_series = pd.Series(reference)
    sig_series = pd.Series(signal)
    
    # Rolling baseline (10th percentile)
    ref_baseline = ref_series.rolling(window_size, center=True, min_periods=1).quantile(0.1)
    sig_baseline = sig_series.rolling(window_size, center=True, min_periods=1).quantile(0.1)
    
    # Calculate dF/F
    dff = (signal - sig_baseline.values) / (reference - ref_baseline.values)
    
    return dff


def fast_dff_calculation(isos_df: pd.DataFrame,
                        grabda_df: pd.DataFrame,
                        method: str = 'percentile',
                        downsample_to: Optional[float] = None,
                        **kwargs) -> pd.DataFrame:
    """Calculate dFF with optimized methods for large datasets.
    
    Args:
        isos_df: Isosbestic DataFrame
        grabda_df: GrabDA DataFrame
        method: 'percentile' (fastest), 'rolling', or 'airpls' (slowest)
        downsample_to: Target sampling rate for downsampling (None = no downsampling)
        **kwargs: Additional parameters for baseline correction
        
    Returns:
        DataFrame with Time and Data (dFF) columns
    """
    print(f"Fast dFF calculation...")
    print(f"  Input size: {len(grabda_df):,} samples")
    print(f"  Method: {method}")
    
    # Downsample if requested
    if downsample_to is not None:
        print(f"  Downsampling to {downsample_to} Hz...")
        isos_df = downsample_signal(isos_df, target_fs=downsample_to)
        grabda_df = downsample_signal(grabda_df, target_fs=downsample_to)
    
    # Calculate dFF based on method
    if method == 'percentile':
        percentile = kwargs.get('percentile', 10.0)
        dff = simple_baseline_correction(
            isos_df['Data'].values,
            grabda_df['Data'].values,
            percentile=percentile
        )
        print(f"  ✓ Percentile baseline ({percentile}th percentile)")
        
    elif method == 'rolling':
        window_size = kwargs.get('window_size', 1000)
        dff = rolling_baseline_correction(
            isos_df['Data'].values,
            grabda_df['Data'].values,
            window_size=window_size
        )
        print(f"  ✓ Rolling baseline (window: {window_size})")
        
    elif method == 'airpls':
        import photometry_functions as pf
        dff = pf.get_dFF(
            reference=isos_df['Data'].values,
            signal=grabda_df['Data'].values,
            **kwargs
        )
        print(f"  ✓ airPLS baseline correction")
    else:
        raise ValueError(f"Unknown method: {method}")
    
    # Create output DataFrame
    result = pd.DataFrame({
        'Time': grabda_df['Time'].values,
        'Data': dff
    })
    
    print(f"✓ dFF calculation complete!")
    print(f"  Output size: {len(result):,} samples")
    print(f"  dFF range: [{result['Data'].min():.3f}, {result['Data'].max():.3f}]")
    
    return result


def estimate_processing_time(n_samples: int, method: str = 'airpls') -> str:
    """Estimate processing time for dFF calculation.
    
    Args:
        n_samples: Number of samples
        method: Baseline correction method
        
    Returns:
        Estimated time as string
    """
    # Rough estimates based on complexity
    if method == 'percentile':
        seconds = n_samples / 1_000_000.0  # ~1 second per million
        return f"~{seconds:.1f} seconds"
    elif method == 'rolling':
        seconds = n_samples / 100_000.0  # ~1 second per 100k
        return f"~{seconds:.1f} seconds"
    elif method == 'airpls':
        # airPLS is O(n²) in worst case
        if n_samples > 1_000_000:
            return f">{(n_samples/1_000_000)**1.5:.0f} minutes (VERY SLOW!)"
        else:
            seconds = (n_samples / 100_000.0) ** 1.5 * 10
            return f"~{seconds:.1f} seconds"
    return "unknown"


def plot_motion_diagnostics(time_arr, grabda_arr, isos_arr, fs, window_s=20.0, step_s=1.0, save_path=None):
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
        save_path: Optional path to save the SVG plot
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
    
    if save_path:
        import os
        try:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, format='svg', bbox_inches='tight')
            print(f"✓ Saved diagnostics plot to {save_path}")
        except Exception as e:
            print(f"Failed to save plot: {e}")
            
    plt.show()    
