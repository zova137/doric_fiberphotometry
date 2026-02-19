import ipywidgets as widgets
from IPython.display import display
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def create_artifact_removal_ui(isos_df, grabda_df):
    """
    Creates an interactive UI for manually removing artifacts and interpolating data.
    """
    
    # --- Widgets ---
    
    # Text areas for multiple start/end times (one pair per line)
    # Format: StartTime, EndTime
    intervals_text = widgets.Textarea(
        value='',
        placeholder='e.g.,\n10.5, 12.0\n150.2, 155.8',
        description='Artifact Intervals (Start, End):',
        disabled=False,
        layout=widgets.Layout(width='50%', height='150px')
    )
    
    channel_selector = widgets.Dropdown(
        options=['Both', 'Isosbestic', 'GrabDA'],
        value='Both',
        description='Apply to:',
        disabled=False,
    )
    
    interpolation_method = widgets.Dropdown(
        options=['linear', 'time', 'index', 'values', 'nearest', 'zero', 'slinear', 'quadratic', 'cubic', 'barycentric', 'krogh', 'polynomial', 'spline', 'piecewise_polynomial', 'from_derivatives', 'pchip', 'akima'],
        value='linear',
        description='Interpolation:',
        disabled=False,
    )

    process_button = widgets.Button(
        description='Remove & Interpolate',
        button_style='danger', # 'success', 'info', 'warning', 'danger' or ''
        tooltip='Click to remove artifacts and interpolate',
        icon='check'
    )
    
    output_area = widgets.Output()

    # --- logic ---
    
    def process_artifacts(b):
        with output_area:
            output_area.clear_output()
            
            # Parse intervals
            intervals = []
            raw_text = intervals_text.value.strip()
            if not raw_text:
                print("No intervals provided.")
                return

            try:
                for line in raw_text.split('\n'):
                    if ',' in line:
                        start, end = map(float, line.split(','))
                        if start < end:
                            intervals.append((start, end))
                        else:
                            print(f"Invalid interval (Start >= End): {line}")
                    else:
                         if line.strip():
                            print(f"Invalid format (missing comma): {line}")
            except ValueError as e:
                print(f"Error parsing intervals: {e}")
                return
            
            if not intervals:
                print("No valid intervals found.")
                return

            print(f"Processing {len(intervals)} artifacts...")
            
            # Helper function to process a single dataframe
            def remove_and_interpolate(df, name):
                if df is None or df.empty:
                    print(f"Warning: {name} dataframe is empty or None.")
                    return df
                
                df_clean = df.copy()
                
                # Check column match
                if 'Time' not in df_clean.columns or 'Data' not in df_clean.columns:
                     print(f"Error: {name} dataframe missing 'Time' or 'Data' columns.")
                     return df
                
                points_removed = 0
                
                # Set values to NaN in artifact intervals
                for start, end in intervals:
                    mask = (df_clean['Time'] >= start) & (df_clean['Time'] <= end)
                    count = mask.sum()
                    if count > 0:
                        df_clean.loc[mask, 'Data'] = np.nan
                        points_removed += count
                
                if points_removed == 0:
                    print(f"{name}: No data points found in the specified intervals.")
                    return df_clean

                # Interpolate
                # We need to set Time as index usually for 'time' method, but 'linear' works on values if index matches
                # For safety, let's interpolate based on index (assuming standard sampling) or just default linear
                
                print(f"{name}: Removed {points_removed} points. Interpolating using '{interpolation_method.value}' method...")
                
                try:
                    df_clean['Data'] = df_clean['Data'].interpolate(method=interpolation_method.value, limit_direction='both')
                except Exception as e:
                     print(f"Interpolation failed for {name}: {e}")
                
                return df_clean

            # Apply to selected channels
            global isos_df, grabda_df # Update global variables
            
            if channel_selector.value in ['Both', 'Isosbestic']:
                if 'isos_df' in globals():
                     isos_df = remove_and_interpolate(globals()['isos_df'], "Isosbestic")
                else:
                     print("Global isos_df not found.")

            if channel_selector.value in ['Both', 'GrabDA']:
                if 'grabda_df' in globals():
                     grabda_df = remove_and_interpolate(globals()['grabda_df'], "GrabDA")
                else:
                     print("Global grabda_df not found.")
            
            print("Done!")
            
            # --- Plotting Results ---
            plt.figure(figsize=(12, 6))
            
            if 'isos_df' in globals() and globals()['isos_df'] is not None:
                 plt.plot(globals()['isos_df']['Time'], globals()['isos_df']['Data'], label='Isosbestic (Cleaned)', color='blue', alpha=0.6)
            
            if 'grabda_df' in globals() and globals()['grabda_df'] is not None:
                 plt.plot(globals()['grabda_df']['Time'], globals()['grabda_df']['Data'], label='GrabDA (Cleaned)', color='green', alpha=0.6)
            
            # Highlight intervals
            for start, end in intervals:
                plt.axvspan(start, end, color='red', alpha=0.2, label='Artifact Region')
            
            # Deduplicate labels
            handles, labels = plt.gca().get_legend_handles_labels()
            by_label = dict(zip(labels, handles))
            plt.legend(by_label.values(), by_label.keys())
            
            plt.title("Data After Manual Artifact Removal")
            plt.xlabel("Time (s)")
            plt.ylabel("Signal")
            plt.show()

    process_button.on_click(process_artifacts)

    # --- Display ---
    print("Enter artifact intervals (Start time, End time) below. One interval per line.")
    display(intervals_text, channel_selector, interpolation_method, process_button, output_area)

# Run the UI setup
if 'isos_df' in globals() and 'grabda_df' in globals():
    create_artifact_removal_ui(isos_df, grabda_df)
else:
    print("Dataframes not found. Please load data first.")
