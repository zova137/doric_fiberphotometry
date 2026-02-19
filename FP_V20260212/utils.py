"""
Utility functions for file operations and common tasks.

This module provides reusable utilities for saving data, managing paths,
and other common operations throughout the analysis pipeline.
"""
from pathlib import Path
from typing import Optional
import pandas as pd
import datetime
import os


def ensure_directory(path: Path) -> Path:
    """Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Path object or string representing the directory
        
    Returns:
        Path object for the directory
    """
    if isinstance(path, str):
        path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_dataframe(df: pd.DataFrame, 
                   base_path: str, 
                   name: str,
                   timestamp: bool = False,
                   create_dir: bool = True) -> str:
    """Save DataFrame to CSV with consistent handling.
    
    Args:
        df: DataFrame to save
        base_path: Base directory path
        name: Filename (without extension)
        timestamp: Whether to add timestamp to filename
        create_dir: Whether to create directory if it doesn't exist
        
    Returns:
        Full path where file was saved
        
    Raises:
        ValueError: If DataFrame is empty
    """
    if df.empty:
        raise ValueError(f"Cannot save empty DataFrame: {name}")
    
    # Add timestamp if requested
    if timestamp:
        now = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{now}.csv"
    else:
        filename = f"{name}.csv"
    
    # Create full path
    base_path = Path(base_path)
    if create_dir:
        ensure_directory(base_path)
    
    filepath = base_path / filename
    
    # Save DataFrame
    df.to_csv(filepath, index=False)
    print(f"✓ Saved: {filepath}")
    
    return str(filepath)


def save_figure(fig, filepath: str, dpi: int = 300, 
                format: Optional[str] = None, create_dir: bool = True):
    """Save matplotlib figure with consistent handling.
    
    Args:
        fig: Matplotlib figure object
        filepath: Full path for saving (including extension)
        dpi: Resolution for raster formats
        format: Output format (if None, inferred from filepath)
        create_dir: Whether to create directory if it doesn't exist
        
    Returns:
        Path where figure was saved
    """
    filepath = Path(filepath)
    
    # Create directory if needed
    if create_dir:
        ensure_directory(filepath.parent)
    
    # Save figure
    if format is None:
        format = filepath.suffix.lstrip('.')
    
    fig.savefig(filepath, dpi=dpi, bbox_inches='tight', format=format)
    print(f"✓ Figure saved: {filepath}")
    
    return str(filepath)


def get_base_filename(file_path: str) -> str:
    """Extract base filename from path (without extension).
    
    Args:
        file_path: Full file path
        
    Returns:
        Base filename without extension
        
    Example:
        >>> get_base_filename("/path/to/data.doric")
        "data"
    """
    return Path(file_path).stem


def create_output_structure(base_path: str, file_identifier: str):
    """Create standard output directory structure.
    
    Args:
        base_path: Base project directory
        file_identifier: Identifier for this analysis (e.g., filename)
        
    Returns:
        Dictionary with paths to Figs and Data directories
    """
    base = Path(base_path)
    
    structure = {
        'figs': base / file_identifier / 'Figs',
        'data': base / file_identifier / 'Data',
    }
    
    # Create all directories
    for path in structure.values():
        ensure_directory(path)
    
    return structure


def load_dataframe_safely(filepath: str, required_columns: Optional[list] = None) -> pd.DataFrame:
    """Load DataFrame from CSV with validation.
    
    Args:
        filepath: Path to CSV file
        required_columns: List of column names that must be present
        
    Returns:
        Loaded DataFrame
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If required columns are missing
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    df = pd.read_csv(filepath)
    
    if required_columns:
        missing = set(required_columns) - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
    
    print(f"✓ Loaded: {filepath} ({len(df)} rows)")
    return df


def save_all_dataframes(globals_dict: dict, output_dir: str, 
                       prefix: str = '', timestamp: bool = True):
    """Save all DataFrames from globals() dictionary.
    
    Args:
        globals_dict: globals() dictionary
        output_dir: Directory to save DataFrames
        prefix: Optional prefix for filenames
        timestamp: Whether to add timestamp
        
    Returns:
        List of saved file paths
    """
    saved_files = []
    output_dir = Path(output_dir)
    ensure_directory(output_dir)
    
    for var_name, value in globals_dict.items():
        if isinstance(value, pd.DataFrame) and not value.empty:
            name = f"{prefix}_{var_name}" if prefix else var_name
            try:
                filepath = save_dataframe(value, output_dir, name, timestamp=timestamp)
                saved_files.append(filepath)
            except Exception as e:
                print(f"✗ Error saving {var_name}: {e}")
    
    print(f"\n✓ Saved {len(saved_files)} DataFrames to {output_dir}")
    return saved_files
