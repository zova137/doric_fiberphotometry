"""
Visualization module for fiber photometry analysis.

This module provides plotting functions for event-aligned signals, PSTH plots,
and heatmaps. All functions use configuration from AnalysisConfig for consistent
styling and parameters.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import math
import scipy.stats as stats
from typing import Optional, Tuple, List
from analysis_config import AnalysisConfig


class PhotometryPlotter:
    """Handle all plotting operations for photometry data."""
    
    def __init__(self, config: Optional[AnalysisConfig] = None):
        """Initialize plotter with configuration.
        
        Args:
            config: Analysis configuration object
        """
        self.config = config if config is not None else AnalysisConfig()
        
    def plot_event_traces(self, 
                         event_signals: pd.DataFrame,
                         layout: str = 'overlay',
                         title: Optional[str] = None,
                         save_path: Optional[str] = None) -> plt.Figure:
        """Plot individual event traces.
        
        Args:
            event_signals: DataFrame with MultiIndex (Event, Time) and Data column
            layout: 'overlay' for all traces on one plot, 'grid' for separate subplots
            title: Custom plot title
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        if layout == 'overlay':
            return self._plot_traces_overlay(event_signals, title, save_path)
        elif layout == 'grid':
            return self._plot_traces_grid(event_signals, title, save_path)
        else:
            raise ValueError(f"Unknown layout: {layout}. Use 'overlay' or 'grid'")
    
    def _plot_traces_overlay(self, 
                            event_signals: pd.DataFrame,
                            title: Optional[str] = None,
                            save_path: Optional[str] = None) -> plt.Figure:
        """Plot all event traces overlaid on single plot."""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Get unique event indices
        event_indices = event_signals.index.get_level_values('Event').unique()
        
        for event_index in event_indices:
            # Extract signal for this event
            event_signal = event_signals.xs(event_index, level='Event')
            ax.plot(event_signal.index, event_signal['Data'], 
                   label=f'Event {event_index}', alpha=0.7)
        
        ax.set_xlabel('Time (s) relative to event', fontsize=11)
        ax.set_ylabel('z-dF/F', fontsize=11)
        ax.set_title(title or 'Event-Aligned Signals', fontsize=14, fontweight='bold')
        ax.set_ylim(self.config.y_min, self.config.y_max)
        ax.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.5)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=self.config.dpi, format=self.config.format)
        
        return fig
    
    def _plot_traces_grid(self,
                         event_signals: pd.DataFrame,
                         title: Optional[str] = None,
                         save_path: Optional[str] = None) -> plt.Figure:
        """Plot event traces in grid layout (3 columns)."""
        event_indices = event_signals.index.get_level_values('Event').unique()
        num_events = len(event_indices)
        
        # Calculate grid dimensions
        rows = math.ceil(num_events / 3)
        fig, axs = plt.subplots(rows, 3, figsize=(18, 6 * rows))
        axs = axs.flatten() if num_events > 1 else [axs]
        
        for i, event_index in enumerate(event_indices):
            event_signal = event_signals.xs(event_index, level='Event')
            
            axs[i].plot(event_signal.index, event_signal['Data'], 
                       color='limegreen', linewidth=2)
            axs[i].axvline(x=0, color='red', linestyle='--', linewidth=1)
            axs[i].set_xlabel('Time (s) relative to event')
            axs[i].set_ylabel('z-dF/F')
            axs[i].set_ylim(self.config.y_min, self.config.y_max)
            axs[i].set_title(f'Event {event_index}')
            axs[i].grid(True, alpha=0.3)
        
        # Turn off unused subplots
        for i in range(num_events, len(axs)):
            axs[i].axis('off')
        
        fig.suptitle(title or 'Event-Aligned Signals', fontsize=16, fontweight='bold')
        plt.tight_layout(rect=[0, 0.03, 1, 0.97])
        
        if save_path:
            fig.savefig(save_path, dpi=self.config.dpi, format=self.config.format)
        
        return fig
    
    def create_psth_data(self,
                        event_signals: pd.DataFrame,
                        method: str = 'ci',
                        decimal_places: int = 2) -> pd.DataFrame:
        """Create PSTH DataFrame with error estimates.
        
        Args:
            event_signals: Event-aligned signals DataFrame
            method: 'std' for standard deviation, 'ci' for 95% CI, 'minmax' for min/max
            decimal_places: Decimal places for time rounding
            
        Returns:
            DataFrame with Time, Average Signal, and error columns
        """
        # Ensure Time is a column
        if 'Time' in event_signals.index.names:
            event_signals = event_signals.reset_index()
        
        # Round time values
        event_signals['Time'] = event_signals['Time'].round(decimal_places)
        
        if method == 'std':
            psth_data = event_signals.groupby('Time')['Data'].agg(['mean', 'std']).reset_index()
            psth_data.columns = ['Time', 'Average Signal', 'Standard Deviation']
            
        elif method == 'ci':
            psth_data = event_signals.groupby('Time')['Data'].agg(['mean', 'std', 'count']).reset_index()
            psth_data['sem'] = psth_data['std'] / np.sqrt(psth_data['count'])
            psth_data['t_critical'] = psth_data['count'].apply(lambda x: stats.t.ppf(0.975, x-1))
            psth_data['moe'] = psth_data['t_critical'] * psth_data['sem']
            psth_data['Lower 95% CI'] = psth_data['mean'] - psth_data['moe']
            psth_data['Upper 95% CI'] = psth_data['mean'] + psth_data['moe']
            psth_data = psth_data[['Time', 'mean', 'Lower 95% CI', 'Upper 95% CI']]
            psth_data.columns = ['Time', 'Average Signal', 'Lower 95% CI', 'Upper 95% CI']
            
        elif method == 'minmax':
            psth_data = event_signals.groupby('Time')['Data'].agg(['mean', 'min', 'max']).reset_index()
            psth_data.columns = ['Time', 'Average Signal', 'Minimum Signal', 'Maximum Signal']
            
        else:
            raise ValueError(f"Unknown method: {method}. Use 'std', 'ci', or 'minmax'")
        
        return psth_data
    
    def plot_psth(self,
                 psth_data: pd.DataFrame,
                 color: str = 'blue',
                 label: str = 'Signal',
                 ax: Optional[plt.Axes] = None,
                 peak_window: Tuple[float, float] = (0, 2),
                 save_path: Optional[str] = None) -> plt.Figure:
        """Plot PSTH with error bands.
        
        Args:
            psth_data: PSTH DataFrame from create_psth_data()
            color: Line color
            label: Signal label for legend
            ax: Existing axes to plot on (creates new if None)
            peak_window: Time window for peak detection (start, end)
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 6))
        else:
            fig = ax.figure
        
        # Find peak in specified window
        filtered_df = psth_data[psth_data['Time'].between(*peak_window)]
        if len(filtered_df) > 0:
            peak_value = filtered_df['Average Signal'].max()
            peak_time = filtered_df.loc[filtered_df['Average Signal'].idxmax(), 'Time']
        else:
            peak_value = psth_data['Average Signal'].max()
            peak_time = psth_data.loc[psth_data['Average Signal'].idxmax(), 'Time']
        
        # Plot mean
        time_points = psth_data['Time']
        mean_values = psth_data['Average Signal']
        ax.plot(time_points, mean_values, label=f'Average {label}', color=color, linewidth=2)
        
        # Add error bands
        if 'Standard Deviation' in psth_data.columns:
            std_dev = psth_data['Standard Deviation']
            ax.fill_between(time_points, mean_values - std_dev, mean_values + std_dev,
                           color=color, alpha=0.3)
            title_suffix = 'with Standard Deviation'
        elif 'Lower 95% CI' in psth_data.columns:
            ax.fill_between(time_points, psth_data['Lower 95% CI'], psth_data['Upper 95% CI'],
                           color=color, alpha=0.3)
            title_suffix = 'with 95% CI'
        else:
            ax.fill_between(time_points, psth_data['Minimum Signal'], psth_data['Maximum Signal'],
                           color=color, alpha=0.3)
            title_suffix = 'with Min-Max Range'
        
        # Highlight peak
        ax.scatter(peak_time, peak_value, color=color, marker='o', s=100,
                  label=f'Peak {peak_value:.2f}', edgecolor='black', zorder=5)
        ax.axvline(x=peak_time, color=color, linestyle='--', alpha=0.7)
        
        # Event occurrence line
        ax.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.5, label='Event')
        
        # Formatting
        ax.set_xlabel('Time (s)', fontsize=11)
        ax.set_ylabel('z-dF/F', fontsize=11)
        ax.set_title(f'PSTH {title_suffix}', fontsize=14, fontweight='bold')
        ax.set_ylim(self.config.y_min, self.config.y_max)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=self.config.dpi, format=self.config.format)
        
        return fig
    
    def plot_heatmap(self,
                    event_signals: pd.DataFrame,
                    peak_window: Tuple[float, float] = (0, 2),
                    title: Optional[str] = None,
                    save_path: Optional[str] = None) -> plt.Figure:
        """Create heatmap of event-aligned signals.
        
        Args:
            event_signals: Event signals DataFrame
            peak_window: Time window for peak detection
            title: Custom plot title
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        # Round Time to avoid floating point mismatch during pivot
        # Use configured decimal places (default 2 for 100Hz/10ms)
        events_copy = event_signals.copy()
        if 'Time' in events_copy.index.names:
            events_copy = events_copy.reset_index()
            
        decimals = getattr(self.config, 'psth_decimal_places', 2)
        events_copy['Time'] = events_copy['Time'].round(decimals)

        # Pivot data for heatmap
        pivoted_df = events_copy.pivot(
            index='Event', columns='Time', values='Data'
        )
        
        # Create figure
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Use single color gradient (viridis)
        sns.heatmap(pivoted_df, cmap='viridis', ax=ax)
        
        # Find peak in window
        peak_data = pivoted_df.loc[:, peak_window[0]:peak_window[1]]
        max_value = peak_data.max().max()
        max_location = peak_data.stack().idxmax()
        
        event_pos = pivoted_df.index.get_loc(max_location[0])
        time_pos = pivoted_df.columns.get_loc(max_location[1])
        
        # Highlight peak
        ax.scatter(time_pos, event_pos + 0.5, color='red', s=100,
                  label=f'Peak: {max_value:.2f}', edgecolor='white', zorder=5)
        ax.axvline(x=time_pos, color='red', linestyle='--', alpha=0.7, label='Peak Time')
        
        # Mark event time
        time_labels = pivoted_df.columns.values
        if 0 in time_labels:
            zero_index = list(time_labels).index(0)
            ax.axvline(x=zero_index, color='white', linestyle='--', linewidth=2, label='Event Time')
        
        # Set x-axis to show time values at 1-second intervals
        time_min = int(np.floor(time_labels.min()))
        time_max = int(np.ceil(time_labels.max()))
        
        # Create ticks at 1-second intervals
        tick_times = list(range(time_min, time_max + 1, 1))
        tick_indices = []
        tick_labels = []
        
        for tick_time in tick_times:
            # Find closest time point to this tick
            closest_idx = np.argmin(np.abs(time_labels - tick_time))
            if abs(time_labels[closest_idx] - tick_time) < 0.1:  # Within 0.1s tolerance
                tick_indices.append(closest_idx)
                tick_labels.append(tick_time)
        
        # Set ticks
        ax.set_xticks(tick_indices)
        ax.set_xticklabels(tick_labels)
        
        # Formatting
        ax.set_xlabel('Time (s)', fontsize=11)
        ax.set_ylabel('Trial Number', fontsize=11)
        ax.set_title(title or 'Event Heatmap', fontsize=14, fontweight='bold')
        ax.legend()
        
        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=self.config.dpi, format=self.config.format)
        
        return fig
    
    def plot_comparison(self,
                       event_data_dict: dict,
                       plot_type: str = 'psth',
                       layout: str = 'overlay',
                       save_path: Optional[str] = None) -> plt.Figure:
        """Compare multiple event types.
        
        Args:
            event_data_dict: Dict of {event_type: psth_data or event_signals}
            plot_type: 'psth' or 'traces'
            layout: 'overlay' for single plot, 'grid' for subplots
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure object
        """
        colors = ['blue', 'green', 'red', 'purple', 'orange']
        
        if layout == 'overlay':
            fig, ax = plt.subplots(figsize=(14, 7))
            
            for i, (event_type, data) in enumerate(event_data_dict.items()):
                color = colors[i % len(colors)]
                
                if plot_type == 'psth':
                    self.plot_psth(data, color=color, label=event_type, ax=ax)
                else:
                    # Plot traces overlay
                    event_indices = data.index.get_level_values('Event').unique()
                    for event_idx in event_indices:
                        event_signal = data.xs(event_idx, level='Event')
                        ax.plot(event_signal.index, event_signal['Data'],
                               color=color, alpha=0.3)
            
            ax.set_title('Event Type Comparison', fontsize=14, fontweight='bold')
            
        else:  # grid layout
            n_events = len(event_data_dict)
            fig, axs = plt.subplots(1, n_events, figsize=(7 * n_events, 6))
            if n_events == 1:
                axs = [axs]
            
            for i, (event_type, data) in enumerate(event_data_dict.items()):
                color = colors[i % len(colors)]
                
                if plot_type == 'psth':
                    self.plot_psth(data, color=color, label=event_type, ax=axs[i])
                    axs[i].set_title(f'{event_type} PSTH')
                else:
                    self._plot_traces_overlay(data, title=f'{event_type} Traces', save_path=None)
        
        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=self.config.dpi, format=self.config.format)
        
        return fig


# Convenience functions for backward compatibility
def plot_cut_signals(cut_signals_df, y_min, y_max):
    """Legacy function - plot event traces overlay."""
    config = AnalysisConfig(y_min=y_min, y_max=y_max)
    plotter = PhotometryPlotter(config)
    return plotter.plot_event_traces(cut_signals_df, layout='overlay')


def plot_cut_signals_separated(cut_signals_df, y_min, y_max):
    """Legacy function - plot event traces in grid."""
    config = AnalysisConfig(y_min=y_min, y_max=y_max)
    plotter = PhotometryPlotter(config)
    return plotter.plot_event_traces(cut_signals_df, layout='grid')


def heatmap_plot(df):
    """Legacy function - plot heatmap."""
    plotter = PhotometryPlotter()
    return plotter.plot_heatmap(df)
