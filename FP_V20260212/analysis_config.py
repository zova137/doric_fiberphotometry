"""
Configuration module for fiber photometry analysis.

This module centralizes all configurable parameters for the analysis pipeline,
making it easy to adjust settings without modifying core code.
"""
from dataclasses import dataclass, field
from typing import Tuple
from pathlib import Path


@dataclass
class AnalysisConfig:
    """Central configuration for photometry analysis.
    
    This class holds all configurable parameters used throughout the analysis,
    organized by their purpose.
    """
    
    # ==================== Plot Parameters ====================
    y_min: float = -2
    """Minimum Y-axis value for plots"""
    
    y_max: float = 4
    """Maximum Y-axis value for plots"""
    
    plot_dpi: int = 300
    """Resolution for saved figures"""
    
    plot_format: str = 'png'
    """Default format for saving figures ('png', 'svg', etc.)"""
    
    # ==================== Signal Processing ====================
    sampling_rate: float = 100
    """Sampling rate in Hz"""
    
    smooth_window: int = 10
    """Window size for signal smoothing"""
    
    cutoff_freq: float = 10
    """Cutoff frequency for filtering in Hz"""
    
    lambda_airpls: float = 5e11
    """Lambda parameter for airPLS baseline correction"""
    
    porder: int = 10
    """Polynomial order for baseline correction"""
    
    # ==================== Time Windows ====================
    baseline_window: Tuple[float, float] = (-4, -2)
    """Time window for baseline calculation (start, end) in seconds"""
    
    response_window: Tuple[float, float] = (0, 2)
    """Time window for response analysis (start, end) in seconds"""
    
    init_speed_window: Tuple[float, float] = (0, 0.1)
    """Time window for initial speed calculation"""
    
    # ==================== Event Configuration ====================
    event_types: Tuple[str, ...] = ('Init', 'Success', 'Fail')
    """Event types to analyze"""
    
    # ==================== File Paths ====================
    output_base_dir: str = './Figs'
    """Base directory for figure outputs"""
    
    data_output_dir: str = './Data'
    """Base directory for data outputs"""
    
    # ==================== PSTH Configuration ====================
    psth_decimal_places: int = 2
    """Number of decimal places for time binning in PSTH"""
    
    confidence_level: float = 0.95
    """Confidence level for confidence intervals"""

    psth_time_before: float = 2.0
    """Time before event onset for PSTH (seconds)"""

    psth_time_after: float = 8.0
    """Time after event onset for PSTH (seconds)"""
    
    def get_output_dir(self, subdir: str = '') -> Path:
        """Get output directory path, creating if necessary.
        
        Args:
            subdir: Optional subdirectory name
            
        Returns:
            Path object for the output directory
        """
        if subdir:
            path = Path(self.output_base_dir) / subdir
        else:
            path = Path(self.output_base_dir)
        return path
    
    def get_data_dir(self, subdir: str = '') -> Path:
        """Get data output directory path.
        
        Args:
            subdir: Optional subdirectory name
            
        Returns:
            Path object for the data directory
        """
        if subdir:
            path = Path(self.data_output_dir) / subdir
        else:
            path = Path(self.data_output_dir)
        return path
    
    @property
    def dpi(self) -> int:
        """Alias for plot_dpi for cleaner API."""
        return self.plot_dpi
    
    @property
    def format(self) -> str:
        """Alias for plot_format for cleaner API."""
        return self.plot_format


# Default configuration instance
default_config = AnalysisConfig()
