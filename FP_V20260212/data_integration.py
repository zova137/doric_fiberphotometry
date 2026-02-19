"""
Helper utilities for integrating with existing Doric file loading workflow.

This module provides compatibility functions to bridge between the old
FileSelector/dataexplorer workflow and the new modular event processing.
"""
import pandas as pd
import sys
from pathlib import Path
from typing import Tuple, Optional


def setup_old_imports(parent_dir: str = '..'):
    """Add parent directory to Python path for importing old modules.
    
    Args:
        parent_dir: Path to directory containing dataexplorer and photometry_functions
    """
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
    print(f"✓ Added {parent_dir} to Python path")


def load_classified_events(file_selector) -> pd.DataFrame:
    """Load classified events CSV from FileSelector path.
    
    Args:
        file_selector: FileSelector instance with loaded file
        
    Returns:
        DataFrame with classified events (Type, Time, Sample_Number columns)
        
    Raises:
        FileNotFoundError: If classified events file doesn't exist
    """
    events_path = file_selector.file_path.split('.')[0] + '/Data/classified_events.csv'
    
    try:
        events_df = pd.read_csv(events_path)
        print(f"✓ Loaded classified events: {len(events_df)} events")
        print(f"  Event types: {events_df['Type'].value_counts().to_dict()}")
        return events_df
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Classified events file not found: {events_path}\n"
            "Please run event classification in your main notebook first."
        )


def create_signal_dataframe(time_array, data_array) -> pd.DataFrame:
    """Create signal DataFrame from time and data arrays.
    
    Args:
        time_array: Array of time values
        data_array: Array of signal values (e.g., dFF)
        
    Returns:
        DataFrame with Time and Data columns
    """
    return pd.DataFrame({
        'Time': time_array,
        'Data': data_array
    })


def prepare_doric_data_for_processing(file_selector, 
                                      photometry_functions=None,
                                      use_dff: bool = True,
                                      fast_method: Optional[str] = 'auto',
                                      downsample_to: Optional[float] = None,
                                      **dff_params) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Complete data preparation from Doric file to ready-for-processing format.
    
    This is a convenience function that:
    1. Loads data from FileSelector
    2. Calculates dFF if requested (with performance optimization for large datasets)
    3. Creates properly formatted DataFrames
    4. Loads classified events
    
    Args:
        file_selector: FileSelector instance with loaded Doric file
        photometry_functions: Imported pf module (optional if using fast_method)
        use_dff: Whether to calculate dFF (vs using raw signal)
        fast_method: 'auto', 'percentile', 'rolling', 'airpls', or None
                    'auto' uses percentile for >1M samples, airpls otherwise
        downsample_to: Target sampling rate for downsampling (None = no downsampling)
        **dff_params: Parameters to pass to get_dFF function
        
    Returns:
        Tuple of (signal_df, events_df) ready for event_processor
        
    Example:
        >>> # For large datasets (FAST - recommended!)
        >>> signal_df, events_df = prepare_doric_data_for_processing(
        ...     file_selector, fast_method='percentile', downsample_to=100
        ... )
        >>> 
        >>> # For small datasets with airPLS
        >>> signal_df, events_df = prepare_doric_data_for_processing(
        ...     file_selector, pf, fast_method='airpls'
        ... )
    """
    from performance_utils import fast_dff_calculation, estimate_processing_time
    
    # Get raw data
    isos_df = file_selector.get_isos_df()
    grabda_df = file_selector.get_grabda_df()
    
    n_samples = len(grabda_df)
    print(f"Loaded Doric data:")
    print(f"  Isosbestic: {n_samples:,} samples")
    print(f"  GrabDA: {n_samples:,} samples")
    
    # Auto-select method based on data size
    if fast_method == 'auto':
        if n_samples > 1_000_000:
            fast_method = 'percentile'
            print(f"\n⚡ Auto-selected FAST method (dataset > 1M samples)")
        else:
            fast_method = 'airpls'
            print(f"\n✓ Using standard airPLS (dataset < 1M samples)")
    
    # Calculate dFF if requested
    if use_dff:
        if fast_method in ['percentile', 'rolling']:
            # Use optimized methods
            signal_df = fast_dff_calculation(
                isos_df, grabda_df,
                method=fast_method,
                downsample_to=downsample_to,
                **dff_params
            )
        elif fast_method == 'airpls':
            # Use traditional airPLS
            if photometry_functions is None:
                raise ValueError("photometry_functions required for airpls method")
            
            # Estimate time
            est_time = estimate_processing_time(n_samples, 'airpls')
            print(f"\n⏱️  Estimated processing time: {est_time}")
            
            if n_samples > 1_000_000:
                print(f"⚠️  WARNING: Large dataset! Consider using fast_method='percentile'")
            
            # Apply downsampling if requested
            if downsample_to is not None:
                from performance_utils import downsample_signal
                isos_df = downsample_signal(isos_df, target_fs=downsample_to)
                grabda_df = downsample_signal(grabda_df, target_fs=downsample_to)
            
            params = {
                'smooth_win': 10,
                'fs': 100,
                'norm': True,
                **dff_params
            }
            
            dff_signal = photometry_functions.get_dFF(
                reference=isos_df['Data'].values,
                signal=grabda_df['Data'].values,
                **params
            )
            
            signal_df = create_signal_dataframe(
                grabda_df['Time'].values,
                dff_signal
            )
            print(f"✓ Calculated dFF with airPLS: {params}")
        else:
            raise ValueError(f"Unknown fast_method: {fast_method}")
    else:
        signal_df = create_signal_dataframe(
            grabda_df['Time'].values,
            grabda_df['Data'].values
        )
        print("✓ Using raw GrabDA signal")
    
    # Load classified events
    events_df = load_classified_events(file_selector)
    
    print(f"\n✓ Data preparation complete!")
    print(f"  Signal range: [{signal_df['Data'].min():.3f}, {signal_df['Data'].max():.3f}]")
    print(f"  Time range: [{signal_df['Time'].min():.2f}, {signal_df['Time'].max():.2f}] sec")
    
    return signal_df, events_df


# For backward compatibility - create variable names matching old workflow
def create_legacy_variable_names(all_events: dict) -> dict:
    """Create variable names matching old notebook format.
    
    Args:
        all_events: Dictionary from extract_all_event_types
        
    Returns:
        Dictionary with old-style variable names
        
    Example:
        >>> all_events = extract_all_event_types(signal_df, events_df)
        >>> legacy_vars = create_legacy_variable_names(all_events)
        >>> centralized_signals_df_Init = legacy_vars['centralized_signals_df_Init']
    """
    return {
        'centralized_signals_df_Init': all_events.get('Init'),
        'centralized_signals_df_Success': all_events.get('Success'),
        'centralized_signals_df_Fail': all_events.get('Fail'),
    }
