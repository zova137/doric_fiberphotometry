
# --- Found in Cell 2 ---
import plotter as plotter_module
import os, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, clear_output
from scipy import stats as scipy_stats

sys.path.insert(0, '..')
import dataexplorer as de

from analysis_config import AnalysisConfig
from performance_utils import downsample_signal, compute_dff_grabda
from event_processor import EventProcessor

plt.rcParams.update({
    'figure.dpi': 100,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'font.size': 11
})

config = AnalysisConfig(
    baseline_window=(-4, -2),
    response_window=(0, 2),
    y_min=-3, y_max=3
)
TARGET_FS   = 100
TIME_BEFORE = 5
TIME_AFTER  = 5
PLOT_WINDOW = 60

state = {'isos_raw': None, 'grabda_raw': None}
print('✓ Setup complete')
# --- End Cell ---
