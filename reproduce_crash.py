
import sys
import numpy as np
import time
from photometry_functions import airPLS

def test_airpls_memory(size):
    print(f"Testing airPLS with size {size}...")
    x = np.random.randn(size)
    try:
        start = time.time()
        # parameters from the traceback or typical values
        # lambd=5e11 is very large? user code had self.lambd_widget.value. 
        # get_dFF default is 5e11.
        airPLS(x, lambda_=1e5, porder=1, itermax=5) 
        end = time.time()
        print(f"Success! Time: {end-start:.2f}s")
    except Exception as e:
        print(f"Failed with error: {e}")

if __name__ == "__main__":
    sizes = [100_000, 1_000_000, 5_000_000, 10_000_000]
    for size in sizes:
        test_airpls_memory(size)
