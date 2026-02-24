import numpy as np
import pandas as pd
from sklearn.linear_model import Lasso
import scipy.signal as signal
from scipy.sparse import csc_matrix, eye, diags
from scipy.sparse.linalg import spsolve, cg
import ipywidgets as widgets
import matplotlib.pyplot as plt
from IPython.display import display, clear_output
import math
import seaborn as sns
import scipy.stats as stats
from scipy.stats import zscore

'''
get_zdFF.py calculates standardized dF/F signal based on calcium-idependent 
and calcium-dependent signals commonly recorded using fiber photometry calcium imaging

Ocober 2019 Ekaterina Martianova ekaterina.martianova.1@ulaval.ca 

Reference:
  (1) Martianova, E., Aronson, S., Proulx, C.D. Multi-Fiber Photometry 
      to Record Neural Activity in Freely Moving Animal. J. Vis. Exp. 
      (152), e60278, doi:10.3791/60278 (2019)
      https://www.jove.com/video/60278/multi-fiber-photometry-to-record-neural-activity-freely-moving

'''

def get_dFF(reference,signal_data,smooth_win=10, fs=100,remove=0,lambd=5e11,porder=10,itermax=50 , norm=True, progress_callback=None): 
  '''
  Calculates z-score dF/F signal based on fiber photometry calcium-idependent 
  and calcium-dependent signals
  '''
  # Apply the sharp low-pass filter (removed as per user request)
  # reference = sharp_low_pass_filter(reference, cutoff=smooth_win, order=10 , fs=fs)
  # signal_data = sharp_low_pass_filter(signal_data, cutoff=smooth_win, order=10 , fs=fs)
  
  # Remove slope using airPLS algorithm 
  # Bleaching correction
  print("Starting airPLS on reference signal...")
  r_base=airPLS(reference,lambda_=lambd,porder=porder,itermax=itermax, progress_callback=progress_callback)
  print("Finished airPLS on reference signal. Starting airPLS on signal...")
  s_base=airPLS(signal_data,lambda_=lambd,porder=porder,itermax=itermax, progress_callback=progress_callback) 
  print("Finished airPLS on signal.") 

 # Remove baseline and the begining of recording
  reference = (reference[remove:] - r_base[remove:])
  signal_data = (signal_data[remove:] - s_base[remove:])   

 # Align reference signal to DA signal using non-negative robust linear regression
  lin = Lasso(alpha=0.0001,precompute=True,max_iter=1000,
              positive=True, random_state=9999, selection='random')
  n = len(reference)

  lin.fit(reference.reshape(n,1), signal_data.reshape(n,1))
  reference_predict = lin.predict(reference.reshape(n,1)).reshape(n,)
  signal_data = (signal_data - reference_predict)

# Z-score signals 
  if norm:
    reference_predict = (reference_predict - np.median(reference_predict)) / np.std(reference_predict)
    signal_data = (signal_data - np.median(signal_data)) / np.std(signal_data)
 
 # dFF    
  dFF = (signal_data - reference_predict)
 
  return dFF

def sharp_low_pass_filter(data, cutoff=10, fs=100, order=4):
    """
    Applies a sharp low-pass Butterworth filter to the input data.
    """
    import scipy.signal as signal
    # Normalize the cutoff frequency with the Nyquist frequency
    nyquist = 0.5 * fs
    normal_cutoff = cutoff / nyquist
    
    # Design a Butterworth low-pass filter with the specified sharpness 
    b, a = signal.cheby2(order , 60, normal_cutoff, btype='low', analog=False)
    # Apply the filter to the data using zero-phase filtering   
    filtered_data = signal.filtfilt(b, a, data)
    return filtered_data

def smooth_signal(x,window_len=10,window='blackman'):
    """smooth the data using a window with requested size."""
    if x.ndim != 1:
        raise(ValueError, "smooth only accepts 1 dimension arrays.")
    if x.size < window_len:
        raise(ValueError, "Input vector needs to be bigger than window size.")
    if window_len<3:
        return x
    if not window in ['flat', 'hanning', 'hamming', 'bartlett', 'blackman']:
        raise(ValueError, "Window is one of 'flat', 'hanning', 'hamming', 'bartlett', 'blackman'")
    s=np.r_[x[window_len-1:0:-1],x,x[-2:-window_len-1:-1]]
    if window == 'flat': # Moving average
        w=np.ones(window_len,'d')
    else:
        w=eval('np.'+window+'(window_len)')
    y=np.convolve(w/w.sum(),s,mode='valid')
    return y[(int(window_len/2)-1):-int(window_len/2)]

def WhittakerSmooth(x,w,lambda_,porder=1, penalty_matrix=None):
    '''
    Penalized least squares algorithm for background fitting
    Optimized to use precomputed penalty matrix and fast direct solver
    '''
    x = np.asarray(x)
    m = x.size
    
    if penalty_matrix is None:
        E = eye(m, format='csc')
        D = E
        for i in range(porder):
            D = D[1:] - D[:-1]
        penalty_matrix = lambda_ * D.T @ D

    W = diags(w, 0, shape=(m, m))
    A = W + penalty_matrix
    B = W @ x
    
    # Using cg (Conjugate Gradient) instead of spsolve to avoid memory crashes on very large signals
    # spsolve (direct solver) is faster but memory-intensive due to LU factorization
    background, info = cg(A, B, rtol=1e-6, maxiter=500)
    if info != 0:
        print(f"Warning: CG solver iteration status: {info} (could not converge fully)")
        
    return background

def airPLS(x, lambda_=100, porder=1, itermax=15, progress_callback=None):
    '''
    Adaptive iteratively reweighted penalized least squares for baseline fitting
    '''
    m=x.shape[0]
    w=np.ones(m)
    
    # Precompute constant penalty matrix once for all iterations
    print(f"Precomputing penalty matrix (order {porder})...")
    E = eye(m, format='csc')
    D = E
    for i in range(porder):
        D = D[1:] - D[:-1]
    penalty_matrix = lambda_ * D.T @ D

    for i in range(1,itermax+1):
        if progress_callback:
            progress_callback()
        z=WhittakerSmooth(x, w, lambda_, porder, penalty_matrix=penalty_matrix)
        d=x-z
        dssn=np.abs(d[d<0].sum())
        if(dssn<0.001*(abs(x)).sum() or i==itermax):
            if(i==itermax): print('WARING max iteration reached!')
            # If we converge early, we should still update the progress bar for the remaining iterations of this call
            if progress_callback:
                for _ in range(itermax - i):
                    progress_callback()
            break
        w[d>=0]=0 # d>0 means that this point is part of a peak, so its weight is set to 0 in order to ignore it
        w[d<0]=np.exp(i*np.abs(d[d<0])/dssn)
        w[0]=np.exp(i*(d[d<0]).max()/dssn) 
        w[-1]=w[0]
    return z

def calculate_sample_rate(df):
    df = df.sort_values(by='Time')
    time_diffs = df['Time'].diff().dropna()
    avg_time_diff = time_diffs.mean()
    if avg_time_diff != 0:
        sample_rate = 1 / avg_time_diff
    else:
        sample_rate = float('inf')
    return sample_rate

def calculate_window_len(cutoff_freq, sample_rate):
    nyquist_rate = sample_rate / 2
    normalized_cutoff = cutoff_freq / nyquist_rate  # Normalize the cutoff frequency
    window_len = int(0.44 / normalized_cutoff)
    if window_len % 2 != 0:
        window_len += 1
    if window_len < 4:
        window_len = 4
    return window_len

def normalize_signal(df, column='Data'):
    normalized_df = df.copy()
    normalized_df[column] = zscore(normalized_df[column])
    return normalized_df

def normalize_signal2(df, column='Data'):
    max_val=df['Data'].max()
    min_val=df['Data'].min()
    diff = max_val - min_val
    normal_df=(2*(df['Data'] - min_val)/diff)-1
    return normal_df

def create_psth_with_std(filtered_signal_df, decimal_places=2):
    if 'Time' in filtered_signal_df.index.names:
        filtered_signal_df = filtered_signal_df.reset_index()
    filtered_signal_df['Time'] = filtered_signal_df['Time'].round(decimal_places)
    psth_data = filtered_signal_df.groupby('Time')['Data'].agg(['mean', 'std']).reset_index()
    psth_data.columns = ['Time', 'Average Signal', 'Standard Deviation']
    return psth_data

def create_psth_with_ci(filtered_signal_df, decimal_places=2):
    if 'Time' in filtered_signal_df.index.names:
        filtered_signal_df = filtered_signal_df.reset_index()
    filtered_signal_df['Time'] = filtered_signal_df['Time'].round(decimal_places)
    psth_data = filtered_signal_df.groupby('Time')['Data'].agg(['mean', 'std', 'count']).reset_index()
    psth_data['sem'] = psth_data['std'] / np.sqrt(psth_data['count'])
    psth_data['t_critical'] = psth_data['count'].apply(lambda x: stats.t.ppf(0.975, x-1))
    psth_data['moe'] = psth_data['t_critical'] * psth_data['sem']
    psth_data['Lower 95% CI'] = psth_data['mean'] - psth_data['moe']
    psth_data['Upper 95% CI'] = psth_data['mean'] + psth_data['moe']
    psth_data = psth_data[['Time', 'mean', 'Lower 95% CI', 'Upper 95% CI']]
    psth_data.columns = ['Time', 'Average Signal', 'Lower 95% CI', 'Upper 95% CI']
    return psth_data

def create_psth_with_min_max(filtered_signal_df, decimal_places=2):
    if 'Time' in filtered_signal_df.index.names:
        filtered_signal_df = filtered_signal_df.reset_index()
    filtered_signal_df['Time'] = filtered_signal_df['Time'].round(decimal_places)
    psth_data = filtered_signal_df.groupby('Time')['Data'].agg(['mean', 'min', 'max']).reset_index()
    psth_data.columns = ['Time', 'Average Signal', 'Minimum Signal', 'Maximum Signal']
    return psth_data

def plot_cut_signals(cut_signals_df,y_min,y_max):
    plt.figure(figsize=(12, 6))
    event_indices = cut_signals_df.index.get_level_values('Event').unique()
    for event_index in event_indices:
        event_signal = cut_signals_df.xs(event_index, level='Event')
        plt.plot(event_signal['Time'], event_signal['Data'], label=f'Event {event_index}')
    plt.xlabel('Time(S) relative to event')
    plt.ylabel('z-dF/F')
    plt.title('Cut Signals Around Each Event')
    plt.legend()
    plt.ylim(y_min, y_max)
    plt.show()

def plot_cut_signals_seperated(cut_signals_df,y_min,y_max):
    event_indices = cut_signals_df.index.get_level_values('Event').unique()
    num_events = len(event_indices)
    rows = math.ceil(num_events / 3)
    fig, axs = plt.subplots(rows, 3, figsize=(18, 6 * rows))
    axs = axs.flatten()
    for i, event_index in enumerate(event_indices):
        event_signal = cut_signals_df.xs(event_index, level='Event')
        axs[i].plot(event_signal['Time'], event_signal['Data'], color = 'limegreen', label=f'Event {event_index}')
        axs[i].axvline(x=0, color='red', linestyle='--')
        axs[i].set_xlabel('Time(S) relative to event')
        axs[i].set_ylabel('z-dF/F')
        axs[i].set_ylim(y_min, y_max)
        axs[i].legend()
    for i in range(num_events, len(axs)):
        axs[i].axis('off')    
    plt.suptitle('Cut Signals Around Each Event')
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()

def heatmap_plot(df):
    pivoted_df = df.reset_index().pivot_table(index='Event', columns='Time', values='Data', aggfunc='mean')
    plt.figure(figsize=(12, 8))
    cmap = sns.color_palette("Spectral", as_cmap=True)
    sns.heatmap(pivoted_df, cmap=cmap.reversed())
    plt.title('Heatmap of Signal Data by Time and Event')
    plt.xlabel('Time(S)')
    plt.ylabel('Trial number')
    time_labels = pivoted_df.columns.values
    max_value = pivoted_df.loc[:, 0: 2].max().max()
    max_location = pivoted_df.loc[:, 0: 2].stack().idxmax()
    event_pos = pivoted_df.index.get_loc(max_location[0])
    time_pos = pivoted_df.columns.get_loc(max_location[1])
    search_range = np.arange(time_labels.min(),time_labels.max()+1)
    indices = np.nonzero(np.isin(time_labels, search_range))[0]
    zero_time_index = None
    if 0 in time_labels:
        zero_time_index = list(time_labels).index(0)
    if zero_time_index is not None and zero_time_index not in indices:
        indices = sorted(np.append(indices, zero_time_index))
    indices = sorted(np.append(indices,list(time_labels).index(max_location[1]) ))
    ticks_to_show = indices
    plt.xticks(ticks_to_show, [time_labels[i] for i in ticks_to_show])
    ydata = len(pivoted_df)
    plt.yticks(np.arange(0.5, ydata+0.5, round(math.log(ydata))), np.arange(1, ydata+1, round(math.log(ydata))))
    if zero_time_index is not None:
        plt.axvline(x=zero_time_index, color='red', linestyle='--', label='Zero Time')
    plt.scatter(time_pos, event_pos+0.5, color='lime', s=50, label=f'Peak:{max_value:.2f}', edgecolor='black', zorder=5)
    plt.axvline(x=time_pos, color='lime', linestyle='--', label='Peak Time')
    plt.legend()
    plt.show()

def plot_psth_with_std_cloud(psth_df,y_min,y_max,color,signal_name):
    filtered_df = psth_df[psth_df['Time'].between(0, 2)]
    time_points = filtered_df['Time']
    mean_values = filtered_df['Average Signal']
    peak_value = mean_values.max()
    peak_time = time_points[mean_values.idxmax()]
    time_points = psth_df['Time']
    mean_values = psth_df['Average Signal']
    std_deviation = psth_df['Standard Deviation']
    plt.figure(figsize=(12, 6))
    plt.plot(time_points, mean_values, label=f'Average {signal_name}', color=color)
    plt.fill_between(time_points, mean_values - std_deviation, mean_values + std_deviation, color=color, alpha=0.3)
    plt.scatter(peak_time, peak_value, color=color, marker='o', label=f'Peak {peak_value:.2f}')
    plt.axvline(x=peak_time, color='lime', linestyle='--')
    current_ticks = np.array(plt.xticks()[0])
    new_ticks = np.sort(np.append(current_ticks, peak_time))
    plt.xticks(new_ticks, labels=[f'{tick:.2f}' if tick != peak_time else f'{tick:.2f}' for tick in new_ticks])
    plt.xlabel('Time')
    plt.ylabel('z-dF/F')
    plt.title('Peri-Stimulus Time Histogram (PSTH) with Standard Deviation')
    plt.axvline(x=0, color='red', linestyle='--')
    plt.legend()
    plt.grid(True)
    plt.ylim(y_min, y_max)
    plt.tight_layout()
    plt.show()

def plot_psth_with_CI_cloud(psth_df, y_min, y_max,color,signal_name):
    filtered_df = psth_df[psth_df['Time'].between(0, 2)]
    time_points = filtered_df['Time']
    mean_values = filtered_df['Average Signal']
    peak_value = mean_values.max()
    peak_time = time_points[mean_values.idxmax()]
    time_points = psth_df['Time']
    mean_values = psth_df['Average Signal']
    min_signal = psth_df['Lower 95% CI']
    max_signal = psth_df['Upper 95% CI']
    plt.plot(time_points, mean_values, label=f'Average {signal_name}', color=color)
    plt.fill_between(time_points, min_signal, max_signal, color=color, alpha=0.3)
    plt.scatter(peak_time, peak_value, color=color, marker='o', label=f'Peak {peak_value:.2f}')
    plt.axvline(x=peak_time, color=color, linestyle='--')
    current_ticks = np.array(plt.xticks()[0])
    new_ticks = np.sort(np.append(current_ticks, peak_time))
    plt.xticks(new_ticks, labels=[f'{tick:.2f}' if tick != peak_time else f'{tick:.2f}' for tick in new_ticks])
    plt.xlabel('Time')
    plt.ylabel('z-dF/F')
    plt.title('Peri-Stimulus Time Histogram (PSTH) with 95% CI')
    plt.axvline(x=0, color='red', linestyle='--')
    plt.legend()
    plt.grid(True)
    plt.ylim(y_min, y_max)
    plt.tight_layout()

def plot_psth_with_min_max_range(psth_df, y_min, y_max,color,signal_name):
    filtered_df = psth_df[psth_df['Time'].between(0, 2)]
    time_points = filtered_df['Time']
    mean_values = filtered_df['Average Signal']
    peak_value = mean_values.max()
    peak_time = time_points[mean_values.idxmax()]
    time_points = psth_df['Time']
    mean_values = psth_df['Average Signal']
    min_signal = psth_df['Minimum Signal']
    max_signal = psth_df['Maximum Signal']
    plt.figure(figsize=(12, 6))
    plt.plot(time_points, mean_values, label=f'Average {signal_name}', color=color)
    plt.fill_between(time_points, min_signal, max_signal, color=color, alpha=0.3)
    plt.scatter(peak_time, peak_value, color=color, marker='o', label=f'Peak {peak_value:.2f}')
    plt.axvline(x=peak_time, color=color, linestyle='--')
    current_ticks = np.array(plt.xticks()[0])
    new_ticks = np.sort(np.append(current_ticks, peak_time))
    plt.xticks(new_ticks, labels=[f'{tick:.2f}' if tick != peak_time else f'{tick:.2f}' for tick in new_ticks])
    plt.xlabel('Time')
    plt.ylabel('z-dF/F')
    plt.title('Peri-Stimulus Time Histogram (PSTH) with Min-Max Range')
    plt.axvline(x=0, color='red', linestyle='--')
    plt.legend()
    plt.grid(True)
    plt.ylim(y_min, y_max)
    plt.tight_layout()
    plt.show()

def plot_psth(psth_df, y_min, y_max,color,signal_name,pos):
    filtered_df = psth_df[psth_df['Time'].between(0, 2)]
    time_points = filtered_df['Time']
    mean_values = filtered_df['Average Signal']
    peak_value = mean_values.max()
    peak_time = time_points[mean_values.idxmax()]
    time_points = psth_df['Time']
    mean_values = psth_df['Average Signal']
    pos.plot(time_points, mean_values, label=f'{signal_name}', color=color)
    if 'Standard Deviation' in psth_df.columns:        
        std_deviation = psth_df['Standard Deviation']
        pos.fill_between(time_points, mean_values - std_deviation, mean_values + std_deviation, color=color, alpha=0.3)
        pos.set_title('Peri-Stimulus Time Histogram (PSTH) with SDT')
    elif 'Lower 95% CI' in psth_df.columns:        
        min_signal = psth_df['Lower 95% CI']
        max_signal = psth_df['Upper 95% CI']
        pos.fill_between(time_points, min_signal, max_signal, color=color, alpha=0.3)
        pos.set_title('Peri-Stimulus Time Histogram (PSTH) with 95% CI')
    else:
        min_signal = psth_df['Minimum Signal']
        max_signal = psth_df['Maximum Signal']
        pos.fill_between(time_points, min_signal, max_signal, color=color, alpha=0.3)
        pos.set_title('Peri-Stimulus Time Histogram (PSTH) with Min and Max')
    pos.scatter(peak_time, peak_value, color=color, marker='o', label=f'Peak {peak_value:.2f}')
    pos.axvline(x=peak_time, color=color, linestyle='--')
    current_ticks = np.array(plt.xticks()[0])
    new_ticks = np.sort(np.append(current_ticks, peak_time))
    pos.set_xticks(new_ticks, labels=[f'{tick:.2f}' if tick != peak_time else f'{tick:.2f}' for tick in new_ticks])
    pos.set_xlabel('Time(S)')
    pos.set_ylabel('z-dF/F')
    pos.axvline(x=0, color='red', linestyle='--')
    pos.legend()
    pos.grid(True)
    pos.set_ylim(y_min, y_max)
    plt.tight_layout()

def plot_psth_auc(psth_df,y_min,y_max,color,signal_name):
    time_points = psth_df['Time']
    mean_values = psth_df['Average Signal']
    plt.plot(time_points, mean_values, label=f'Average {signal_name}', color=color)
    plt.fill_between(time_points[time_points < 0], mean_values[time_points < 0], color='purple', alpha=0.3)
    plt.fill_between(time_points[time_points >= 0], mean_values[time_points >= 0], color='purple', alpha=0.3)
    plt.axvline(x=0, color='red', linestyle='--')
    plt.xlabel('Time(S)')
    plt.ylabel('z-dF/F')
    plt.title('PSTH with Standard Deviation and Highlighted Areas')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.ylim(y_min, y_max)

def plot_auc_bars(psth_df,y_min,y_max):
    before_zero = psth_df[psth_df['Time'] < 0]
    after_zero = psth_df[psth_df['Time'] >= 0]
    auc_before_zero = np.trapz(before_zero['Average Signal'], before_zero['Time'])
    auc_after_zero = np.trapz(after_zero['Average Signal'], after_zero['Time'])
    auc_values = [auc_before_zero, auc_after_zero]
    labels = ['AUC Before event', 'AUC After event']
    colors = ['gray', 'green']
    plt.figure(figsize=(12, 6))
    plt.bar(labels, auc_values, color=colors)
    plt.title('Area Under Curve')
    plt.ylabel('Averaged Area') 
    plt.tight_layout()
    plt.ylim(y_min, y_max)
    plt.show()

def plot_auc_bars_with_duration(psth_df,y_min,y_max,bd=(-1,0),ad=(0,3)):
    start, end = bd
    before_zero = psth_df[psth_df['Time'].between(start, end)]
    start, end = ad
    after_zero = psth_df[psth_df['Time'].between(start, end)]
    auc_before_zero = np.trapz(before_zero['Average Signal'], before_zero['Time'])
    auc_after_zero = np.trapz(after_zero['Average Signal'], after_zero['Time'])
    auc_values = [auc_before_zero, auc_after_zero]
    labels = ['AUC Before event', 'AUC After event']
    colors = ['gray', 'green']
    plt.figure(figsize=(12, 6))
    plt.bar(labels, auc_values, color=colors)
    plt.title('Area Under Curve')
    plt.ylabel('Averaged Area')
    plt.tight_layout()
    plt.show()

class PhotometryAnalysis:
    def __init__(self,isos_df,grabda_df,classified_events_df,save_callback=None):
        self.isos_df = isos_df
        self.grabda_df = grabda_df
        self.event_df=classified_events_df
        self.save_callback = save_callback
        self.dFF = np.array([])
        self.dFF_Z = np.array([])
        self.signal_df = pd.DataFrame()
        self.setup_widgets()
        self.display_widgets()

    def setup_widgets(self):
        self.cutoff_freq_widget = widgets.IntText(value=10, description='Cutoff Freq:')
        self.remove_widget = widgets.IntText(value=2000, description='remove(ms):')
        self.lambd_widget = widgets.FloatLogSlider(value=6e4, base=10, min=4, max=16, step=0.1, description='lambd:')
        self.porder_widget = widgets.IntText(value=2, description='porder:')
        self.itermax_widget = widgets.IntText(value=50, description='itermax:')
        self.progress_bar = widgets.IntProgress(
            value=0, min=0, max=100, step=1,
            description='Progress:',
            bar_style='info', # 'success', 'info', 'warning', 'danger' or ''
            orientation='horizontal',
            layout=widgets.Layout(width='400px')
        )
        self.button = widgets.Button(description='Run Function')
        self.button.on_click(self.on_button_clicked)
        self.plot_output = widgets.Output()

    def on_button_clicked(self, b):
        ref_df = self.isos_df
        sig_df = self.grabda_df
        sample_rate = calculate_sample_rate(sig_df)
        cutoff_freq = self.cutoff_freq_widget.value
        window_len = calculate_window_len(cutoff_freq, sample_rate)
        remove = int((self.remove_widget.value) * (sample_rate / 1000))
        time_diff = np.diff(sig_df.Time)
        fs = 1 / np.mean(time_diff)

        self.progress_bar.value = 0
        self.progress_bar.max = self.itermax_widget.value * 4 # 2 airPLS per get_dFF, 2 get_dFF calls

        def update_progress():
            self.progress_bar.value += 1

        print(f"--- Starting Photometry Analysis ---")
        print(f"Step 1 of 3: Calculating dF/F (Normalized)...")
        self.dFF = get_dFF(ref_df.Data.values, sig_df.Data.values, remove=remove, smooth_win=window_len, fs=fs,
                                lambd=self.lambd_widget.value, porder=self.porder_widget.value,
                                itermax=self.itermax_widget.value , norm=False, progress_callback=update_progress)
        
        print(f"Step 2 of 3: Calculating Z-score dF/F...")
        self.dFF_Z = get_dFF(ref_df.Data.values, sig_df.Data.values, remove=remove, smooth_win=window_len, fs=fs,
                                lambd=self.lambd_widget.value, porder=self.porder_widget.value,
                                itermax=self.itermax_widget.value , norm=True, progress_callback=update_progress)
        
        print(f"Step 3 of 3: Generating diagnostic plots...")
        self.plot_and_save(ref_df[remove:], sig_df[remove:], self.dFF)
        print(f"--- Analysis Complete ---")

    def plot_and_save(self, isos_df, grabda_df, dFF):
        with self.plot_output:
            clear_output(wait=True)
            fig, ax1 = plt.subplots(figsize=(12, 8))
            plot1 = ax1.plot(isos_df['Time'], isos_df['Data'], 'silver', alpha=0.3, label='Isos', linewidth=0.7)
            plot2 = ax1.plot(grabda_df['Time'], grabda_df['Data'], 'black', alpha=0.3, label='GrabDA', linewidth=0.7)
            plot3 = ax1.plot(isos_df['Time'], dFF, 'limegreen', label='Corrected DA signal', linewidth=0.7)
            ax1.set_xlabel('Time')
            ax1.set_ylabel('Signals ', color='black')
            ax1.set_title('dF/F ')
            ax2 = ax1.twinx()
            plot4 = ax2.plot(isos_df['Time'], self.dFF_Z, 'red', label='Z_scored Corrected DA signal', linewidth=0.7)
            ax2.set_ylabel('Z-dF/F corrected signal', color='red')
            reward_ticks = []
            if not self.event_df.empty and 'Time' in self.event_df.columns and 'Type' in self.event_df.columns:
                reward_cue_times = self.event_df['Time'][self.event_df['Type']=='Init']
                for reward_time in reward_cue_times:
                    reward_ticks = ax2.plot([reward_time, reward_time], [self.dFF_Z.min(), self.dFF_Z.max()], color='k', linestyle='--', linewidth=0.5, label='Init Event')
            
            lines = plot1 + plot2 + plot3 + plot4 + reward_ticks
            labels = [line.get_label() for line in lines]
            ax1.legend(lines, labels, loc='upper right')
            plt.tight_layout()
            plt.show()
            self.signal_df = pd.DataFrame({'Time': isos_df.Time, 'Data': self.dFF_Z})
            self.save_selected_data()

    def display_widgets(self):
        display(self.cutoff_freq_widget, self.remove_widget, self.lambd_widget,
                self.porder_widget, self.itermax_widget, self.progress_bar, self.button, self.plot_output)
    def save_selected_data(self):
        if self.save_callback is not None:
            self.save_callback(self.signal_df)

class SignalExplorer:
    def __init__(self, centralized_signals_df,event_type, save_callback=None):
        self.centralized_signals_df = centralized_signals_df
        self.filtered_signal_df = None
        self.save_callback = save_callback
        self.event_type = event_type
        self.checkboxes = {}
        self.plot_output = widgets.Output()
        self.init_widgets()
        self.display_widgets()

    def save_selected_data(self):
        selected_events = [event for event, cb in self.checkboxes.items() if cb.value]
        self.filtered_signal_df = self.centralized_signals_df[self.centralized_signals_df.index.get_level_values('Event').isin(selected_events)]
        if self.save_callback is not None:
            self.save_callback(self.filtered_signal_df,self.event_type)
    
    def plot_selected_signals(self, selected_events):
        with self.plot_output:
            clear_output(wait=True)
            plt.figure(figsize=(12, 6))
            for event_index in selected_events:
                event_signal = self.centralized_signals_df.xs(event_index, level='Event')
                plt.plot(event_signal['Time'], event_signal['Data'], label=f'Event {event_index}')
            plt.xlabel('Time (relative to event)')
            plt.ylabel('Signal')
            plt.title('Selected Cut Signals')
            plt.legend()
            plt.show()
    
    def on_button_clicked(self, b):
        selected_events = [event for event, cb in self.checkboxes.items() if cb.value]
        self.plot_selected_signals(selected_events)
        self.save_selected_data()
    
    def select_all_handler(self, change):
        for cb in self.checkboxes.values():
            cb.value = change.new
    
    def init_widgets(self):
        event_indices = self.centralized_signals_df.index.get_level_values('Event').unique()
        self.checkboxes = {event: widgets.Checkbox(value=False, description=f'Event {event}') for event in event_indices}
        select_all_checkbox = widgets.Checkbox(description="Select All", value=False)
        select_all_checkbox.observe(self.select_all_handler, names='value')
        n_cols = 6
        n_rows = -(-len(self.checkboxes) // n_cols)
        self.grid_layout = widgets.GridspecLayout(n_rows + 1, n_cols)
        self.grid_layout[0, :] = select_all_checkbox
        for i, event in enumerate(self.checkboxes, start=n_cols):
            self.grid_layout[i // n_cols, i % n_cols] = self.checkboxes[event]
        self.refresh_button = widgets.Button(description="Apply Selection")
        self.refresh_button.on_click(self.on_button_clicked)
    
    def display_widgets(self):
        display(self.grid_layout)
        display(self.refresh_button)
        display(self.plot_output)

def find_nearest(array, value):
    array = np.asarray(array)
    idx = (np.abs(array - value)).argmin()
    return array[idx]

def cut_and_center_signals(signal_df, event_df, time_window, event_type="All"):
    cut_signals = []
    if event_type is not None:
        if event_type != "All":
            event_df = event_df[event_df['Type'] == event_type]
    for _, event in event_df.iterrows():
        nearest_event_time = find_nearest(signal_df['Time'].values, event['Time'])
        window_start = nearest_event_time + time_window[0]
        window_end = nearest_event_time + time_window[1]
        window_mask = (signal_df['Time'] >= window_start) & (signal_df['Time'] <= window_end)
        windowed_signal = signal_df[window_mask].copy()
        windowed_signal['Time'] = (windowed_signal['Time'] - nearest_event_time).round(5)
        cut_signals.append(windowed_signal)
    cut_signals_df = pd.concat(cut_signals, keys=range(1,len(cut_signals)+1), names=['Event', 'Row'])
    return cut_signals_df

def cut_and_center_signals_modified(signal_df, event_df, time_window, event_type="All"):
    cut_signals = []
    event_df = event_df.copy()
    event_df['Ref_Time'] = event_df['Time']
    if event_type != "All":
        if event_type in ["Fail", "Success"]:
            for i, row in event_df.iterrows():
                if row['Type'] in ["Fail", "Success"]:
                    preceding_init = event_df[(event_df['Time'] < row['Time']) & (event_df['Type'] == "Init")].max()
                    if not preceding_init.empty:
                        event_df.at[i, 'Ref_Time'] = preceding_init['Time']
        event_df = event_df[event_df['Type'] == event_type]
    for _, event in event_df.iterrows():
        nearest_event_time = find_nearest(signal_df['Time'].values, event['Ref_Time'])
        window_start = nearest_event_time + time_window[0]
        window_end = nearest_event_time + time_window[1]
        window_mask = (signal_df['Time'] >= window_start) & (signal_df['Time'] <= window_end)
        windowed_signal = signal_df[window_mask].copy()
        windowed_signal['Time'] = (windowed_signal['Time'] - nearest_event_time).round(5)
        cut_signals.append(windowed_signal)
    cut_signals_df = pd.concat(cut_signals, keys=range(1, len(cut_signals)+1), names=['Event', 'Row'])
    return cut_signals_df
