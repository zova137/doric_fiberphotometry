"""
Event processing module for fiber photometry analysis.

This module handles extraction of signals around specific events and applies
baseline correction. Replaces duplicate code blocks for each event type.
"""
import pandas as pd
import numpy as np
from typing import Tuple, Optional
from analysis_config import AnalysisConfig


class EventProcessor:
    """Process and align signals around behavioral events."""
    
    def __init__(self, config: Optional[AnalysisConfig] = None):
        """Initialize event processor.
        
        Args:
            config: Analysis configuration object
        """
        self.config = config or AnalysisConfig()
    
    def extract_event_signals(self, 
                             signal_df: pd.DataFrame,
                             events_df: pd.DataFrame,
                             event_type: str,
                             time_before: float = 5.0,
                             time_after: float = 5.0) -> pd.DataFrame:
        """Extract signals around specific events.
        
        Args:
            signal_df: DataFrame with Time and Data columns
            events_df: DataFrame with event information (Time, Type, Sample_Number)
            event_type: Type of event to extract ('Init', 'Success', 'Fail')
            time_before: Seconds to include before event
            time_after: Seconds to include after event
            
        Returns:
            DataFrame with extracted signals, indexed by Event number
            
        Example:
            >>> processor = EventProcessor()
            >>> init_signals = processor.extract_event_signals(
            ...     signal_df, events_df, 'Init', time_before=4, time_after=6
            ... )
        """
        # Filter events by type
        type_events = events_df[events_df['Type'] == event_type].copy()
        
        if len(type_events) == 0:
            raise ValueError(f"No events found for type: {event_type}")
        
        print(f"Extracting {len(type_events)} {event_type} events...")
        
        all_signals = []
        
        for event_idx, (idx, event) in enumerate(type_events.iterrows(), start=1):
            event_time = event['Time']
            
            # Calculate time window
            start_time = event_time - time_before
            end_time = event_time + time_after
            
            # Extract signal in window
            mask = (signal_df['Time'] >= start_time) & (signal_df['Time'] <= end_time)
            event_signal = signal_df[mask].copy()
            
            if len(event_signal) > 0:
                # Adjust time to be relative to event (event = time 0)
                event_signal['Time'] = event_signal['Time'] - event_time
                event_signal['Event'] = event_idx
                event_signal['Row'] = event_signal.index
                all_signals.append(event_signal)
        
        if not all_signals:
            raise ValueError(f"No signals extracted for {event_type} events")
        
        # Combine all events
        result = pd.concat(all_signals, ignore_index=True)
        
        print(f"✓ Extracted {len(all_signals)} events with {len(result)} total samples")
        
        return result
    
    def centralize_signals(self, 
                          event_signals: pd.DataFrame,
                          baseline_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
        """Apply baseline correction to event-aligned signals.
        
        Subtracts the mean baseline value from each event's signal.
        
        Args:
            event_signals: DataFrame from extract_event_signals
            baseline_window: (start, end) time window for baseline calculation
                           If None, uses config.baseline_window
                           
        Returns:
            DataFrame with baseline-corrected signals
            
        Example:
            >>> centered = processor.centralize_signals(signals, baseline_window=(-4, -2))
        """
        if baseline_window is None:
            baseline_window = self.config.baseline_window
        
        result = event_signals.copy()
        
        # Process each event separately
        for event_num in result['Event'].unique():
            event_mask = result['Event'] == event_num
            event_data = result[event_mask]
            
            # Calculate baseline from specified window
            baseline_mask = (event_data['Time'] >= baseline_window[0]) & \
                           (event_data['Time'] <= baseline_window[1])
            baseline_data = event_data[baseline_mask]['Data']
            
            if len(baseline_data) > 0:
                baseline_mean = baseline_data.mean()
                # Subtract baseline from all samples in this event
                result.loc[event_mask, 'Data'] = result.loc[event_mask, 'Data'] - baseline_mean
            else:
                print(f"⚠ Warning: No baseline data for event {event_num}")
        
        print(f"✓ Baseline correction applied using window {baseline_window}")
        
        return result
    
    def filter_events_by_selection(self,
                                   event_signals: pd.DataFrame,
                                   selected_events: list) -> pd.DataFrame:
        """Filter signals to include only selected events.
        
        Args:
            event_signals: DataFrame with Event column
            selected_events: List of event numbers to keep
            
        Returns:
            Filtered DataFrame
        """
        if not selected_events:
            return event_signals
        
        result = event_signals[event_signals['Event'].isin(selected_events)].copy()
        print(f"✓ Filtered to {len(selected_events)} selected events")
        
        return result
    
    def process_event_type(self,
                          signal_df: pd.DataFrame,
                          events_df: pd.DataFrame,
                          event_type: str,
                          time_before: float = 5.0,
                          time_after: float = 5.0,
                          apply_baseline: bool = True) -> pd.DataFrame:
        """Complete processing pipeline for one event type.
        
        This is a convenience method that combines extraction and centering.
        
        Args:
            signal_df: Raw signal DataFrame
            events_df: Events DataFrame
            event_type: Event type to process
            time_before: Seconds before event
            time_after: Seconds after event
            apply_baseline: Whether to apply baseline correction
            
        Returns:
            Processed DataFrame ready for analysis
            
        Example:
            >>> # Process Init events in one call
            >>> init_data = processor.process_event_type(
            ...     signal_df, events_df, 'Init'
            ... )
        """
        print(f"\n{'='*60}")
        print(f"Processing {event_type} events")
        print(f"{'='*60}")
        
        # Extract signals
        signals = self.extract_event_signals(
            signal_df, events_df, event_type, 
            time_before, time_after
        )
        
        # Apply baseline correction if requested
        if apply_baseline:
            signals = self.centralize_signals(signals)
        
        print(f"✓ {event_type} processing complete\n")
        
        return signals
    
    def get_event_statistics(self, event_signals: pd.DataFrame) -> pd.DataFrame:
        """Calculate basic statistics for each event.
        
        Args:
            event_signals: Processed event signals DataFrame
            
        Returns:
            DataFrame with statistics per event (mean, std, min, max)
        """
        stats = event_signals.groupby('Event')['Data'].agg([
            ('mean', 'mean'),
            ('std', 'std'),
            ('min', 'min'),
            ('max', 'max'),
            ('count', 'count')
        ]).reset_index()
        
        return stats


def extract_all_event_types(signal_df: pd.DataFrame,
                            events_df: pd.DataFrame,
                            config: Optional[AnalysisConfig] = None,
                            **kwargs) -> dict:
    """Extract and process all event types in one call.
    
    This is a high-level convenience function that processes all event types
    defined in the configuration.
    
    Args:
        signal_df: Raw signal DataFrame
        events_df: Events DataFrame
        config: Analysis configuration
        **kwargs: Additional arguments passed to process_event_type
        
    Returns:
        Dictionary mapping event_type -> processed DataFrame
        
    Example:
        >>> all_events = extract_all_event_types(signal_df, events_df)
        >>> init_data = all_events['Init']
        >>> success_data = all_events['Success']
    """
    config = config or AnalysisConfig()
    processor = EventProcessor(config)
    
    results = {}
    
    for event_type in config.event_types:
        try:
            results[event_type] = processor.process_event_type(
                signal_df, events_df, event_type, **kwargs
            )
        except ValueError as e:
            print(f"⚠ Skipping {event_type}: {e}")
            continue
    
    return results
