
import numpy as np
import performance_utils

def test_lowpass_filter():
    fs = 100.0
    t = np.arange(0, 1.0, 1.0/fs)
    # 1 Hz signal + 30 Hz noise
    clean_sig = np.sin(2 * np.pi * 1 * t)
    noise = 0.5 * np.sin(2 * np.pi * 30 * t)
    noisy_sig = clean_sig + noise
    
    # Filter
    filtered = performance_utils.lowpass_filter(noisy_sig, fs, cutoff=5.0)
    
    # Check bounds
    # The noise amplitude is 0.5. Filtered signal should be close to clean_sig.
    # RMS error should be small
    rmse = np.sqrt(np.mean((filtered - clean_sig)**2))
    print(f"RMS Error after filtering: {rmse:.4f}")
    
    # Simple threshold check
    if rmse < 0.2:
        print("✓ Filter verification PASS")
    else:
        print("✗ Filter verification FAIL")

if __name__ == "__main__":
    test_lowpass_filter()
