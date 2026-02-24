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
    
    Uses Next/Previous buttons to select individual events, showing the 
    selected event highlighted and all other events in gray gradient.
    
    Args:
        all_events_dict: Dictionary mapping event type names to DataFrames
                        e.g., {'Init': df_init, 'Success': df_success, 'Failure': df_fail}
        time_before: Time before event to plot (default: 2 seconds)
        time_after: Time after event to plot (default: 4 seconds)
    """
    
    def __init__(self, all_events_dict, time_before=2, time_after=4):
        self.all_events_dict = all_events_dict
        self.original_events_dict = {k: v.copy() if v is not None else None for k, v in all_events_dict.items()}
        self.time_before = time_before
        self.time_after = time_after
        self.current_event_type = None
        self.plot_output = widgets.Output()
        self.selected_event = None
        self.event_numbers = []
        self.rejected_events = {k: [] for k in all_events_dict.keys()}
        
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
        
        # Event navigation buttons
        self.prev_button = widgets.Button(
            description='Previous',
            icon='arrow-left',
            style={'button_color': '#e0e0e0'}
        )
        self.prev_button.on_click(self._on_prev_click)
        
        self.next_button = widgets.Button(
            description='Next',
            icon='arrow-right',
            style={'button_color': '#e0e0e0'}
        )
        self.next_button.on_click(self._on_next_click)
        
        # Event index input
        self.event_input = widgets.BoundedIntText(
            value=1,
            min=1,
            max=1,
            step=1,
            description='Event #:',
            style={'description_width': '60px'}
        )
        self.event_input.observe(self._on_event_input_change, names='value')
        
        # Info label
        self.info_label = widgets.HTML(value="")

        # Rejection widgets
        self.reject_button = widgets.Button(
            description='Reject Event',
            button_style='warning',
            icon='ban',
            style={'button_color': '#ffb74d'}
        )
        self.reject_button.on_click(self._on_reject_current_click)

        self.rejection_text = widgets.Text(
            value='',
            description='Rejected:',
            placeholder='e.g. 1, 4',
            style={'description_width': '65px'},
            layout=widgets.Layout(width='180px')
        )

        self.rejection_reason = widgets.Text(
            value='',
            description='Reason:',
            placeholder='e.g. Artifact',
            style={'description_width': '55px'},
            layout=widgets.Layout(width='200px')
        )

        self.apply_rejections_button = widgets.Button(
            description='Apply',
            button_style='danger',
            icon='check'
        )
        self.apply_rejections_button.on_click(self._on_apply_rejections_click)
        
        # Initialize event navigation for the first event type
        if self.event_type.value:
            self._update_event_navigation()
    
    def _update_event_navigation(self):
        """Update the event navigation state based on current event type."""
        event_type = self.event_type.value
        if not event_type:
            return
        
        df = self.all_events_dict.get(event_type)
        if df is None or len(df) == 0:
            self.event_numbers = []
            return
        
        # Get unique event numbers
        self.event_numbers = sorted(df['Event'].unique())
        
        if self.event_numbers:
            self.event_input.max = max(self.event_numbers)
            self.event_input.min = min(self.event_numbers)
            self.event_input.value = min(self.event_numbers)
            self.selected_event = min(self.event_numbers)
            self._update_button_states()
    
    def _update_button_states(self):
        """Enable/disable buttons based on current selection."""
        if not self.event_numbers:
            self.prev_button.disabled = True
            self.next_button.disabled = True
            return
        
        current_idx = self.event_numbers.index(self.selected_event)
        self.prev_button.disabled = (current_idx == 0)
        self.next_button.disabled = (current_idx == len(self.event_numbers) - 1)

    def _display_widgets(self):
        """Display all widgets."""
        controls = widgets.VBox([
            self.event_type,
            widgets.HBox([self.time_before_slider, self.time_after_slider]),
            widgets.HBox([self.prev_button, self.event_input, self.next_button, self.reject_button]),
            widgets.HBox([self.rejection_text, self.rejection_reason, self.apply_rejections_button]),
            self.info_label
        ])
        
        display(controls)
        display(self.plot_output)
        
        # Initial plot
        if self.event_type.value:
            self._update_plot()
    
    def _on_event_type_change(self, change):
        """Handle event type dropdown change."""
        if hasattr(self, 'rejection_text'):
            event_type = self.event_type.value
            current_rej = self.rejected_events.get(event_type, []) if hasattr(self, 'rejected_events') else []
            if current_rej:
                self.rejection_text.value = ', '.join(map(str, current_rej))
            else:
                self.rejection_text.value = ''
            self.rejection_reason.value = ''
        self._update_event_navigation()
        self._update_plot()
    
    def _on_event_input_change(self, change):
        """Handle event input change."""
        if change.new in self.event_numbers:
            self.selected_event = change.new
            self._update_button_states()
            self._update_plot()
        else:
            # If manually entered value isn't a valid event number, 
            # find closest valid one
            closest = min(self.event_numbers, key=lambda x: abs(x - change.new))
            self.event_input.value = closest

    def _on_prev_click(self, b):
        """Handle previous button click."""
        if not self.event_numbers: return
        current_idx = self.event_numbers.index(self.selected_event)
        if current_idx > 0:
            self.event_input.value = self.event_numbers[current_idx - 1]

    def _on_next_click(self, b):
        """Handle next button click."""
        if not self.event_numbers: return
        current_idx = self.event_numbers.index(self.selected_event)
        if current_idx < len(self.event_numbers) - 1:
            self.event_input.value = self.event_numbers[current_idx + 1]

    def _on_reject_current_click(self, b):
        """Add current event to rejection list."""
        if self.selected_event is not None:
            current_text = self.rejection_text.value.strip()
            if current_text:
                existing_nums = [x.strip() for x in current_text.split(',') if x.strip()]
                if str(self.selected_event) not in existing_nums:
                    self.rejection_text.value = f"{current_text}, {self.selected_event}"
            else:
                self.rejection_text.value = str(self.selected_event)

    def _on_apply_rejections_click(self, b):
        """Remove rejected events from the data and update view."""
        event_type = self.event_type.value
        if not event_type: return
        
        reject_str = self.rejection_text.value.strip()
        
        reject_nums = []
        if reject_str:
            try:
                reject_nums = [int(x.strip()) for x in reject_str.split(',') if x.strip().isdigit()]
            except ValueError:
                pass

        df_orig = self.original_events_dict.get(event_type)
        if df_orig is not None:
            # Filter the dataframe to exclude rejected events
            if reject_nums:
                self.all_events_dict[event_type] = df_orig[~df_orig['Event'].isin(reject_nums)]
            else:
                self.all_events_dict[event_type] = df_orig.copy()
                
            self.rejected_events[event_type] = reject_nums
            
            reason = self.rejection_reason.value.strip()
            reason_str = f" Reason: {reason}" if reason else ""
            
            # Update navigation and plot
            self._update_event_navigation()
            self._update_plot()
            
            # Print success message below the refreshed plot
            with self.plot_output:
                if reject_nums:
                    print(f"[Success] Applied rejections {reject_nums} for {event_type}.{reason_str}")
                else:
                    print(f"[Success] Cleared rejections for {event_type}.")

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
        
        n_total = len(self.event_numbers)
        
        rejected_str = ""
        if hasattr(self, 'rejected_events') and self.rejected_events.get(event_type):    
            rejected_str = f" | <b>Rejected:</b> {self.rejected_events[event_type]}"
            
        # Update info
        self.info_label.value = f"<b>{event_type}:</b> Event {self.selected_event} ({n_total} active events){rejected_str}"
        
        # Plot with custom styling
        with self.plot_output:
            clear_output(wait=True)
            try:
                plt.figure(figsize=(12, 6))
                
                # Plot all events in gray gradient
                for i, event_num in enumerate(self.event_numbers):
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
                        distance = abs(self.event_numbers.index(event_num) - self.event_numbers.index(self.selected_event))
                        max_distance = max(len(self.event_numbers) - 1, 1)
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
                
                # Set y-limits based on FULL range of data to ensure all traces fit
                all_data_values = df['Data'].values
                if len(all_data_values) > 0:
                    y_min, y_max = np.nanmin(all_data_values), np.nanmax(all_data_values)
                    # Add 10% margin
                    margin = (y_max - y_min) * 0.1 if y_max > y_min else 1.0
                    plt.ylim(y_min - margin, y_max + margin)
                
                # Add vertical line at event time
                plt.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.5, label='Event time')
                
                plt.legend(loc='upper right')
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

    def export_all_to_csv(self, filename):
        """Export all event types to a single CSV file.
        
        Args:
            filename: Output filename
        """
        all_data = []
        for event_type, df in self.all_events_dict.items():
            if df is not None and not df.empty:
                df_copy = df.copy()
                df_copy['Event_Type'] = event_type
                all_data.append(df_copy)
                
        if not all_data:
            print("⚠️ No data to export")
            return
            
        combined_df = pd.concat(all_data, ignore_index=True)
        # Reorder columns to put Event_Type first if possible
        cols = combined_df.columns.tolist()
        if 'Event_Type' in cols:
            cols.insert(0, cols.pop(cols.index('Event_Type')))
            combined_df = combined_df[cols]
            
        combined_df.to_csv(filename, index=False)
        print(f"✓ Exported all events to {filename}")
