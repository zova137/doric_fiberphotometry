"""
Interactive trial viewer for comparing different event types.

This module provides a widget-based interface for viewing and comparing
signals across different event types (Init, Success, Failure, etc.).
Uses a slider to select individual events with visual highlighting.
"""
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, clear_output
import numpy as np
import sys
sys.path.insert(0, '..')
import photometry_functions as pf


class TrialViewer:
    """Interactive viewer for trial data across multiple event types.
    
    Uses a slider to select individual events, showing the selected event
    highlighted and all other events in gray gradient.
    
    Args:
        all_events_dict: Dictionary mapping event type names to DataFrames
                        e.g., {'Init': df_init, 'Success': df_success, 'Failure': df_fail}
        time_before: Time before event to plot (default: 2 seconds)
        time_after: Time after event to plot (default: 4 seconds)
    
    Example:
        >>> all_events = {
        ...     'Init': centralized_signals_df_Init,
        ...     'Success': centralized_signals_df_Success,
        ...     'Failure': centralized_signals_df_Failure
        ... }
        >>> viewer = TrialViewer(all_events)
    """
    
    def __init__(self, all_events_dict, time_before=2, time_after=4):
        self.all_events_dict = all_events_dict
        self.time_before = time_before
        self.time_after = time_after
        self.current_event_type = None
        self.plot_output = widgets.Output()
        self.selected_event = None
        
        # Initialize widgets
        self._init_widgets()
        self._display_widgets()
    
    def _init_widgets(self):
        """Initialize all UI widgets."""
        # Get available event types (filter out None values)
        available_types = [k for k, v in self.all_events_dict.items() if v is not None]
        
        if not available_types:
            print("⚠️ No event data available!")
            return
        
        # Event type dropdown
        self.event_type = widgets.Dropdown(
            options=available_types,
            value=available_types[0] if available_types else None,
            description='Event Type:',
            disabled=False,
            style={'description_width': '100px'}
        )
        self.event_type.observe(self._on_event_type_change, names='value')
        
        # Time range sliders
        self.time_before_slider = widgets.FloatSlider(
            value=self.time_before,
            min=0,
            max=10,
            step=0.5,
            description='Time Before:',
            continuous_update=False,
            style={'description_width': '100px'}
        )
        self.time_before_slider.observe(self._on_time_change, names='value')
        
        self.time_after_slider = widgets.FloatSlider(
            value=self.time_after,
            min=0,
            max=10,
            step=0.5,
            description='Time After:',
            continuous_update=False,
            style={'description_width': '100px'}
        )
        self.time_after_slider.observe(self._on_time_change, names='value')
        
        # Event selection slider (will be initialized based on event type)
        self.event_slider = widgets.IntSlider(
            value=1,
            min=1,
            max=1,
            step=1,
            description='Select Event:',
            continuous_update=True,
            readout=True,
            readout_format='d',
            style={'description_width': '100px'}
        )
        self.event_slider.observe(self._on_event_slider_change, names='value')
        
        # Info label
        self.info_label = widgets.HTML(value="")
        
        # Initialize event slider range for the first event type
        if self.event_type.value:
            self._update_event_slider_range()
    
    def _update_event_slider_range(self):
        """Update the event slider range based on current event type."""
        event_type = self.event_type.value
        if not event_type:
            return
        
        df = self.all_events_dict.get(event_type)
        if df is None or len(df) == 0:
            return
        
        # Get unique event numbers
        event_numbers = sorted(df['Event'].unique())
        
        if event_numbers:
            self.event_slider.min = min(event_numbers)
            self.event_slider.max = max(event_numbers)
            self.event_slider.value = min(event_numbers)
            self.selected_event = min(event_numbers)
    
    def _display_widgets(self):
        """Display all widgets."""
        controls = widgets.VBox([
            self.event_type,
            widgets.HBox([self.time_before_slider, self.time_after_slider]),
            self.event_slider,
            self.info_label
        ])
        
        display(controls)
        display(self.plot_output)
        
        # Initial plot
        if self.event_type.value:
            self._update_plot()
    
    def _on_event_type_change(self, change):
        """Handle event type dropdown change."""
        self._update_event_slider_range()
        self._update_plot()
    
    def _on_event_slider_change(self, change):
        """Handle event slider change."""
        self.selected_event = change.new
        self._update_plot()
    
    def _on_time_change(self, change):
        """Handle time slider change."""
        self.time_before = self.time_before_slider.value
        self.time_after = self.time_after_slider.value
        self._update_plot()
    
    def _update_plot(self):
        """Update the plot with current settings."""
        event_type = self.event_type.value
        
        if event_type is None:
            return
        
        df = self.all_events_dict.get(event_type)
        
        if df is None or len(df) == 0:
            with self.plot_output:
                clear_output(wait=True)
                print(f"⚠️ No data available for {event_type}")
            return
        
        # Get all unique event numbers
        all_event_numbers = sorted(df['Event'].unique())
        n_total = len(all_event_numbers)
        
        # Update info
        self.info_label.value = f"<b>{event_type}:</b> Event {self.selected_event} of {n_total} total events"
        
        # Plot with custom styling
        with self.plot_output:
            clear_output(wait=True)
            try:
                plt.figure(figsize=(12, 6))
                
                # Plot all events in gray gradient
                for i, event_num in enumerate(all_event_numbers):
                    event_data = df[df['Event'] == event_num]
                    
                    if event_num == self.selected_event:
                        # Highlighted event - bold and colored
                        plt.plot(
                            event_data['Time'], 
                            event_data['Data'], 
                            color='#2E86AB',  # Blue
                            linewidth=2.5,
                            alpha=1.0,
                            label=f'Event {event_num} (selected)',
                            zorder=100  # Draw on top
                        )
                    else:
                        # Non-selected events - gray gradient
                        # Calculate gray level based on distance from selected
                        distance = abs(all_event_numbers.index(event_num) - all_event_numbers.index(self.selected_event))
                        max_distance = max(len(all_event_numbers) - 1, 1)
                        gray_level = 0.7 + (0.25 * (distance / max_distance))  # 0.7 to 0.95
                        
                        plt.plot(
                            event_data['Time'], 
                            event_data['Data'], 
                            color=str(gray_level),
                            linewidth=0.8,
                            alpha=0.4,
                            zorder=1
                        )
                
                plt.xlabel('Time (s) relative to event', fontsize=11)
                plt.ylabel('z-dF/F', fontsize=11)
                plt.title(f'{event_type} Events - Event {self.selected_event} highlighted', 
                         fontsize=14, fontweight='bold')
                
                # Set x-limits based on time window
                plt.xlim(-self.time_before, self.time_after)
                
                # Set y-limits based on median ± 1*SD for reasonable scaling
                all_data_values = df['Data'].values
                median_val = np.median(all_data_values)
                std_val = np.std(all_data_values)
                y_min = median_val - 1 * std_val
                y_max = median_val + 1 * std_val
                plt.ylim(y_min, y_max)
                
                # Add vertical line at event time
                plt.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.5, label='Event time')
                
                plt.legend(loc='best')
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                plt.show()
                
            except Exception as e:
                print(f"❌ Error plotting {event_type}: {e}")
                import traceback
                traceback.print_exc()

    
    def get_current_data(self):
        """Get the currently selected event type DataFrame.
        
        Returns:
            DataFrame for the currently selected event type
        """
        if self.event_type.value:
            return self.all_events_dict.get(self.event_type.value)
        return None
    
    def get_selected_event_data(self):
        """Get data for the currently selected event number.
        
        Returns:
            DataFrame for the selected event only
        """
        df = self.get_current_data()
        if df is not None and self.selected_event is not None:
            return df[df['Event'] == self.selected_event]
        return None
    
    def export_current(self, filename=None):
        """Export current event type data to CSV.
        
        Args:
            filename: Output filename (default: auto-generated from event type)
        """
        df = self.get_current_data()
        if df is None:
            print("⚠️ No data to export")
            return
        
        if filename is None:
            filename = f"{self.event_type.value}_signals.csv"
        
        df.to_csv(filename)
        print(f"✓ Exported {self.event_type.value} data to {filename}")
    
    def export_selected_event(self, filename=None):
        """Export only the selected event to CSV.
        
        Args:
            filename: Output filename (default: auto-generated)
        """
        df = self.get_selected_event_data()
        if df is None:
            print("⚠️ No event selected")
            return
        
        if filename is None:
            filename = f"{self.event_type.value}_event_{self.selected_event}.csv"
        
        df.to_csv(filename)
        print(f"✓ Exported Event {self.selected_event} to {filename}")
