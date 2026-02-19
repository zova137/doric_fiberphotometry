"""
Statistical analysis module for fiber photometry data.

This module provides functions for calculating statistics on event-aligned signals,
PSTH data, and comparing different event types.
"""
import pandas as pd
import numpy as np
import scipy.stats as stats
from typing import Optional, Tuple, Dict, List
from analysis_config import AnalysisConfig


class PhotometryStatistics:
    """Handle statistical analysis for photometry data."""
    
    def __init__(self, config: Optional[AnalysisConfig] = None):
        """Initialize statistics calculator with configuration.
        
        Args:
            config: Analysis configuration object
        """
        self.config = config if config is not None else AnalysisConfig()
    
    def calculate_event_statistics(self,
                                   event_signals: pd.DataFrame,
                                   time_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
        """Calculate basic statistics for each event.
        
        Args:
            event_signals: DataFrame with MultiIndex (Event, Time) and Data column
            time_window: Optional time window to analyze (start, end)
            
        Returns:
            DataFrame with statistics per event (mean, std, min, max, peak, etc.)
        """
        # Reset index to work with columns
        df = event_signals.reset_index()
        
        # Filter by time window if specified
        if time_window is not None:
            df = df[df['Time'].between(*time_window)]
        
        # Calculate statistics per event
        stats_list = []
        for event_num in df['Event'].unique():
            event_data = df[df['Event'] == event_num]['Data']
            
            stats_dict = {
                'Event': event_num,
                'Mean': event_data.mean(),
                'Std': event_data.std(),
                'Min': event_data.min(),
                'Max': event_data.max(),
                'Peak': event_data.max(),
                'Peak_Time': df[df['Event'] == event_num].loc[event_data.idxmax(), 'Time'],
                'AUC': np.trapezoid(event_data, df[df['Event'] == event_num]['Time'])
            }
            stats_list.append(stats_dict)
        
        return pd.DataFrame(stats_list)
    
    def calculate_baseline_response_stats(self,
                                         event_signals: pd.DataFrame,
                                         baseline_window: Optional[Tuple[float, float]] = None,
                                         response_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
        """Compare baseline vs response periods for each event.
        
        Args:
            event_signals: Event-aligned signals DataFrame
            baseline_window: Time window for baseline (default from config)
            response_window: Time window for response (default from config)
            
        Returns:
            DataFrame with baseline, response, and delta statistics per event
        """
        baseline_window = baseline_window or self.config.baseline_window
        response_window = response_window or self.config.response_window
        
        df = event_signals.reset_index()
        
        stats_list = []
        for event_num in df['Event'].unique():
            event_df = df[df['Event'] == event_num]
            
            # Baseline period
            baseline_data = event_df[event_df['Time'].between(*baseline_window)]['Data']
            baseline_mean = baseline_data.mean()
            baseline_std = baseline_data.std()
            
            # Response period
            response_data = event_df[event_df['Time'].between(*response_window)]['Data']
            response_mean = response_data.mean()
            response_std = response_data.std()
            response_peak = response_data.max()
            
            # Delta (change from baseline)
            delta_mean = response_mean - baseline_mean
            delta_peak = response_peak - baseline_mean
            
            stats_dict = {
                'Event': event_num,
                'Baseline_Mean': baseline_mean,
                'Baseline_Std': baseline_std,
                'Response_Mean': response_mean,
                'Response_Std': response_std,
                'Response_Peak': response_peak,
                'Delta_Mean': delta_mean,
                'Delta_Peak': delta_peak,
                'Percent_Change': (delta_mean / baseline_mean * 100) if baseline_mean != 0 else np.nan
            }
            stats_list.append(stats_dict)
        
        return pd.DataFrame(stats_list)
    
    def calculate_psth_statistics(self,
                                  psth_data: pd.DataFrame,
                                  peak_window: Tuple[float, float] = (0, 2)) -> Dict:
        """Calculate statistics on PSTH data.
        
        Args:
            psth_data: PSTH DataFrame with Time and Average Signal columns
            peak_window: Time window for peak detection
            
        Returns:
            Dictionary with PSTH statistics
        """
        # Filter to peak window
        peak_data = psth_data[psth_data['Time'].between(*peak_window)]
        
        # Find peak
        peak_value = peak_data['Average Signal'].max()
        peak_time = peak_data.loc[peak_data['Average Signal'].idxmax(), 'Time']
        
        # Calculate AUC
        auc = np.trapezoid(psth_data['Average Signal'], psth_data['Time'])
        auc_peak_window = np.trapezoid(peak_data['Average Signal'], peak_data['Time'])
        
        # Overall statistics
        stats_dict = {
            'Peak_Value': peak_value,
            'Peak_Time': peak_time,
            'AUC_Total': auc,
            'AUC_Peak_Window': auc_peak_window,
            'Mean_Signal': psth_data['Average Signal'].mean(),
            'Std_Signal': psth_data['Average Signal'].std()
        }
        
        return stats_dict
    
    def compare_event_types(self,
                           event_data_dict: Dict[str, pd.DataFrame],
                           metric: str = 'mean',
                           time_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
        """Compare statistics across different event types.
        
        Args:
            event_data_dict: Dict of {event_type: event_signals_df}
            metric: Metric to compare ('mean', 'peak', 'auc')
            time_window: Optional time window for analysis
            
        Returns:
            DataFrame with comparison statistics and p-values
        """
        results = []
        
        for event_type, event_signals in event_data_dict.items():
            df = event_signals.reset_index()
            
            # Filter by time window if specified
            if time_window is not None:
                df = df[df['Time'].between(*time_window)]
            
            # Calculate metric for each event
            values = []
            for event_num in df['Event'].unique():
                event_data = df[df['Event'] == event_num]['Data']
                
                if metric == 'mean':
                    values.append(event_data.mean())
                elif metric == 'peak':
                    values.append(event_data.max())
                elif metric == 'auc':
                    event_times = df[df['Event'] == event_num]['Time']
                    values.append(np.trapezoid(event_data, event_times))
            
            results.append({
                'Event_Type': event_type,
                'N_Events': len(values),
                'Mean': np.mean(values),
                'Std': np.std(values),
                'SEM': np.std(values) / np.sqrt(len(values)),
                'Min': np.min(values),
                'Max': np.max(values)
            })
        
        comparison_df = pd.DataFrame(results)
        
        # Perform statistical tests if multiple groups
        if len(event_data_dict) >= 2:
            comparison_df = self._add_statistical_tests(event_data_dict, comparison_df, metric, time_window)
        
        return comparison_df
    
    def _add_statistical_tests(self,
                              event_data_dict: Dict[str, pd.DataFrame],
                              comparison_df: pd.DataFrame,
                              metric: str,
                              time_window: Optional[Tuple[float, float]]) -> pd.DataFrame:
        """Add statistical test results to comparison DataFrame."""
        
        # Collect all values for each event type
        all_values = {}
        for event_type, event_signals in event_data_dict.items():
            df = event_signals.reset_index()
            if time_window is not None:
                df = df[df['Time'].between(*time_window)]
            
            values = []
            for event_num in df['Event'].unique():
                event_data = df[df['Event'] == event_num]['Data']
                if metric == 'mean':
                    values.append(event_data.mean())
                elif metric == 'peak':
                    values.append(event_data.max())
                elif metric == 'auc':
                    event_times = df[df['Event'] == event_num]['Time']
                    values.append(np.trapezoid(event_data, event_times))
            all_values[event_type] = values
        
        # Perform ANOVA if more than 2 groups
        if len(all_values) > 2:
            f_stat, p_value = stats.f_oneway(*all_values.values())
            comparison_df['ANOVA_F'] = f_stat
            comparison_df['ANOVA_p'] = p_value
        
        # Perform pairwise t-tests
        elif len(all_values) == 2:
            types = list(all_values.keys())
            t_stat, p_value = stats.ttest_ind(all_values[types[0]], all_values[types[1]])
            comparison_df['T_Statistic'] = t_stat
            comparison_df['P_Value'] = p_value
            
            # Calculate effect size (Cohen's d)
            mean1, mean2 = np.mean(all_values[types[0]]), np.mean(all_values[types[1]])
            std1, std2 = np.std(all_values[types[0]]), np.std(all_values[types[1]])
            pooled_std = np.sqrt((std1**2 + std2**2) / 2)
            cohens_d = (mean1 - mean2) / pooled_std if pooled_std != 0 else np.nan
            comparison_df['Cohens_D'] = cohens_d
        
        return comparison_df
    
    def export_statistics_table(self,
                               stats_df: pd.DataFrame,
                               output_path: str,
                               format: str = 'csv') -> None:
        """Export statistics table to file.
        
        Args:
            stats_df: Statistics DataFrame
            output_path: Path to save file
            format: Output format ('csv' or 'excel')
        """
        if format == 'csv':
            stats_df.to_csv(output_path, index=False)
        elif format == 'excel':
            stats_df.to_excel(output_path, index=False)
        else:
            raise ValueError(f"Unknown format: {format}. Use 'csv' or 'excel'")
        
        print(f"✓ Statistics exported to {output_path}")


# Convenience functions
def calculate_event_stats(event_signals: pd.DataFrame, 
                         time_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
    """Calculate basic statistics for each event."""
    stats_calc = PhotometryStatistics()
    return stats_calc.calculate_event_statistics(event_signals, time_window)


def compare_events(event_data_dict: Dict[str, pd.DataFrame],
                  metric: str = 'mean',
                  time_window: Optional[Tuple[float, float]] = None) -> pd.DataFrame:
    """Compare statistics across event types."""
    stats_calc = PhotometryStatistics()
    return stats_calc.compare_event_types(event_data_dict, metric, time_window)
