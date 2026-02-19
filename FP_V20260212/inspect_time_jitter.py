import pandas as pd
import numpy as np

# Load event file
file_path = 'results/Analysis_Results/Init_event_signals.csv'
try:
    df = pd.read_csv(file_path)
    print(f"Loaded {file_path}")
    
    # Get Time values for Event 1 and Event 2
    t1 = df[df['Event'] == 1]['Time'].values[:5]
    t2 = df[df['Event'] == 2]['Time'].values[:5]
    
    print("\nEvent 1 first 5 times:")
    print(t1)
    print("\nEvent 2 first 5 times:")
    print(t2)
    
    # Calculate difference
    if len(t1) == len(t2):
        diff = t1 - t2
        print("\nDifference (E1 - E2):")
        print(diff)
        
        is_exact = np.allclose(t1, t2, atol=1e-9)
        print(f"\nAre they exactly equal? {is_exact}")
    
except Exception as e:
    print(e)
