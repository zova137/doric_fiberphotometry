"""
Pipeline integration module for fiber photometry analysis.

This module provides the PhotometryPipeline class that orchestrates the complete
analysis workflow, integrating event processing, visualization, and statistical analysis.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, List, Dict, Tuple
import matplotlib.pyplot as plt

from analysis_config import AnalysisConfig
from event_processor import EventProcessor
from plotter import PhotometryPlotter
from photometry_stats import PhotometryStatistics
import utils


class PhotometryPipeline:
    """Main pipeline for fiber photometry analysis."""
    
    def __init__(self, config: Optional[AnalysisConfig] = None):
        """Initialize pipeline with configuration.
        
        Args:
            config: Analysis configuration object
        """
        self.config = config if config is not None else AnalysisConfig()
        self.processor = EventProcessor(self.config)
        self.plotter = PhotometryPlotter(self.config)
        self.stats = PhotometryStatistics(self.config)
        
        # Data storage
        self.signal_df = None
        self.events_df = None
        self.processed_events = {}  # {event_type: event_signals_df}
        self.psth_data = {}  # {event_type: psth_df}
        self.statistics = {}  # {event_type: stats_df}
        
    def load_data(self, 
                  signal_df: pd.DataFrame, 
                  events_df: pd.DataFrame) -> None:
        """Load signal and events data.
        
        Args:
            signal_df: Photometry signal DataFrame
            events_df: Events DataFrame with classified events
        """
        self.signal_df = signal_df
        self.events_df = events_df
        print(f"✓ Loaded signal data: {len(signal_df)} samples")
        print(f"✓ Loaded events data: {len(events_df)} events")
        
        if 'Type' in events_df.columns:
            event_types = events_df['Type'].unique()
            print(f"  Event types: {list(event_types)}")
    
    def process_events(self, 
                      event_types: Optional[List[str]] = None,
                      time_before: Optional[float] = None,
                      time_after: Optional[float] = None) -> Dict[str, pd.DataFrame]:
        """Extract and process event-aligned signals.
        
        Args:
            event_types: List of event types to process (None = all)
            time_before: Time before event (uses config default if None)
            time_after: Time after event (uses config default if None)
            
        Returns:
            Dictionary of {event_type: event_signals_df}
        """
        if self.signal_df is None or self.events_df is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        # Use default values if not specified (5 seconds before and after)
        time_before = time_before if time_before is not None else 5
        time_after = time_after if time_after is not None else 5
        
        # Determine which event types to process
        if event_types is None:
            if 'Type' in self.events_df.columns:
                event_types = self.events_df['Type'].unique().tolist()
            else:
                event_types = ['All']
        
        # Process each event type
        for event_type in event_types:
            print(f"\nProcessing {event_type} events...")
            
            # Filter events by type
            if event_type == 'All':
                type_events = self.events_df
            else:
                type_events = self.events_df[self.events_df['Type'] == event_type]
            
            # Extract event-aligned signals
            event_signals = self.processor.extract_event_signals(
                self.signal_df,
                self.events_df,
                event_type=event_type,
                time_before=time_before,
                time_after=time_after
            )
            
            # Convert to MultiIndex format (Event, Time) expected by plotter
            event_signals_indexed = event_signals.set_index(['Event', 'Time'])
            
            self.processed_events[event_type] = event_signals_indexed
            print(f"  ✓ Extracted {len(event_signals['Event'].unique())} events")
        
        return self.processed_events
    
    def generate_psth(self, 
                     event_types: Optional[List[str]] = None,
                     method: str = 'ci') -> Dict[str, pd.DataFrame]:
        """Generate PSTH data for event types.
        
        Args:
            event_types: List of event types (None = all processed)
            method: PSTH method ('std', 'ci', or 'minmax')
            
        Returns:
            Dictionary of {event_type: psth_df}
        """
        if not self.processed_events:
            raise ValueError("No processed events. Call process_events() first.")
        
        event_types = event_types or list(self.processed_events.keys())
        
        for event_type in event_types:
            if event_type not in self.processed_events:
                print(f"⚠ Skipping {event_type}: not in processed events")
                continue
            
            psth_df = self.plotter.create_psth_data(
                self.processed_events[event_type],
                method=method
            )
            self.psth_data[event_type] = psth_df
            print(f"✓ Created PSTH for {event_type}")
        
        return self.psth_data
    
    def calculate_statistics(self,
                            event_types: Optional[List[str]] = None,
                            time_window: Optional[Tuple[float, float]] = None) -> Dict[str, pd.DataFrame]:
        """Calculate statistics for event types.
        
        Args:
            event_types: List of event types (None = all processed)
            time_window: Time window for analysis (None = use response window)
            
        Returns:
            Dictionary of {event_type: stats_df}
        """
        if not self.processed_events:
            raise ValueError("No processed events. Call process_events() first.")
        
        event_types = event_types or list(self.processed_events.keys())
        time_window = time_window or self.config.response_window
        
        for event_type in event_types:
            if event_type not in self.processed_events:
                print(f"⚠ Skipping {event_type}: not in processed events")
                continue
            
            stats_df = self.stats.calculate_event_statistics(
                self.processed_events[event_type],
                time_window=time_window
            )
            self.statistics[event_type] = stats_df
            print(f"✓ Calculated statistics for {event_type}: {len(stats_df)} events")
        
        return self.statistics
    
    def plot_all(self,
                event_types: Optional[List[str]] = None,
                plot_types: List[str] = ['psth', 'heatmap', 'traces'],
                save_dir: Optional[str] = None) -> Dict[str, Dict[str, plt.Figure]]:
        """Generate all plots for event types.
        
        Args:
            event_types: List of event types (None = all processed)
            plot_types: Types of plots to generate
            save_dir: Directory to save plots (None = don't save)
            
        Returns:
            Nested dictionary of {event_type: {plot_type: figure}}
        """
        if not self.processed_events:
            raise ValueError("No processed events. Call process_events() first.")
        
        # Create save directory if specified
        if save_dir:
            Path(save_dir).mkdir(parents=True, exist_ok=True)
        
        event_types = event_types or list(self.processed_events.keys())
        figures = {}
        
        for event_type in event_types:
            if event_type not in self.processed_events:
                print(f"⚠ Skipping {event_type}: not in processed events")
                continue
            
            figures[event_type] = {}
            event_data = self.processed_events[event_type]
            
            # PSTH plot
            if 'psth' in plot_types:
                if event_type not in self.psth_data:
                    self.generate_psth([event_type])
                
                save_path = None
                if save_dir:
                    save_path = f"{save_dir}/{event_type}_psth.{self.config.format}"
                
                fig = self.plotter.plot_psth(
                    self.psth_data[event_type],
                    label=event_type,
                    save_path=save_path
                )
                figures[event_type]['psth'] = fig
                print(f"✓ Created PSTH plot for {event_type}")
            
            # Heatmap
            if 'heatmap' in plot_types:
                save_path = None
                if save_dir:
                    save_path = f"{save_dir}/{event_type}_heatmap.{self.config.format}"
                
                fig = self.plotter.plot_heatmap(
                    event_data,
                    title=f"{event_type} Heatmap",
                    save_path=save_path
                )
                figures[event_type]['heatmap'] = fig
                print(f"✓ Created heatmap for {event_type}")
            
            # Individual traces
            if 'traces' in plot_types:
                save_path = None
                if save_dir:
                    save_path = f"{save_dir}/{event_type}_traces.{self.config.format}"
                
                fig = self.plotter.plot_event_traces(
                    event_data,
                    layout='overlay',
                    title=f"{event_type} Event Traces",
                    save_path=save_path
                )
                figures[event_type]['traces'] = fig
                print(f"✓ Created traces plot for {event_type}")
        
        return figures
    
    def compare_event_types(self,
                           event_types: List[str],
                           metric: str = 'peak',
                           time_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
        """Compare statistics across event types.
        
        Args:
            event_types: List of event types to compare
            metric: Metric to compare ('mean', 'peak', 'auc')
            time_window: Time window for analysis
            
        Returns:
            Comparison DataFrame with statistics and p-values
        """
        # Prepare data dictionary
        event_data_dict = {}
        for event_type in event_types:
            if event_type in self.processed_events:
                event_data_dict[event_type] = self.processed_events[event_type]
            else:
                print(f"⚠ Skipping {event_type}: not in processed events")
        
        if len(event_data_dict) < 2:
            raise ValueError("Need at least 2 event types for comparison")
        
        # Calculate comparison statistics
        comparison_df = self.stats.compare_event_types(
            event_data_dict,
            metric=metric,
            time_window=time_window or self.config.response_window
        )
        
        print(f"✓ Compared {len(event_data_dict)} event types")
        return comparison_df
    
    def export_results(self, output_dir: str) -> None:
        """Export all results to directory.
        
        Args:
            output_dir: Output directory path
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Export processed event signals
        for event_type, event_data in self.processed_events.items():
            filepath = output_path / f"{event_type}_event_signals.csv"
            event_data.to_csv(filepath)
            print(f"✓ Exported {event_type} event signals")
        
        # Export PSTH data
        for event_type, psth_df in self.psth_data.items():
            filepath = output_path / f"{event_type}_psth.csv"
            psth_df.to_csv(filepath, index=False)
            print(f"✓ Exported {event_type} PSTH data")
        
        # Export statistics
        for event_type, stats_df in self.statistics.items():
            filepath = output_path / f"{event_type}_statistics.csv"
            stats_df.to_csv(filepath, index=False)
            print(f"✓ Exported {event_type} statistics")
        
        print(f"\n✓ All results exported to {output_dir}")
    
    def run_full_analysis(self,
                         event_types: Optional[List[str]] = None,
                         output_dir: Optional[str] = None,
                         show_plots: bool = True) -> Dict:
        """Run complete end-to-end analysis pipeline.
        
        Args:
            event_types: Event types to analyze (None = all)
            output_dir: Directory for outputs (None = don't save)
            show_plots: Whether to display plots
            
        Returns:
            Dictionary with all results
        """
        print("=" * 60)
        print("PHOTOMETRY ANALYSIS PIPELINE")
        print("=" * 60)
        
        # Step 1: Process events
        print("\n[1/5] Processing events...")
        self.process_events(event_types)
        
        # Step 2: Generate PSTH
        print("\n[2/5] Generating PSTH data...")
        self.generate_psth(event_types)
        
        # Step 3: Calculate statistics
        print("\n[3/5] Calculating statistics...")
        self.calculate_statistics(event_types)
        
        # Step 4: Generate plots
        print("\n[4/5] Generating plots...")
        figures = self.plot_all(event_types, save_dir=output_dir)
        
        # Step 5: Export results
        if output_dir:
            print("\n[5/5] Exporting results...")
            self.export_results(output_dir)
        else:
            print("\n[5/5] Skipping export (no output directory specified)")
        
        # Show plots if requested
        if show_plots:
            plt.show()
        
        print("\n" + "=" * 60)
        print("ANALYSIS COMPLETE")
        print("=" * 60)
        
        return {
            'processed_events': self.processed_events,
            'psth_data': self.psth_data,
            'statistics': self.statistics,
            'figures': figures
        }
