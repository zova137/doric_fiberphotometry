"""
artifact_ui.py
--------------
Artifact detection and removal UI for the FP Steps notebook.

Usage in notebook:
    from importlib import reload
    import artifact_ui; reload(artifact_ui)
    artifact_ui.show(state, plot_window=PLOT_WINDOW)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, clear_output


# ─────────────────────────────────────────────────────────────────────────────
# Core signal-processing helpers (stateless, importable independently)
# ─────────────────────────────────────────────────────────────────────────────

def detect_artifacts(signal, time, z_thresh=4.0, window_s=10.0, fs=None,
                     min_duration_s=0.05, pad_s=0.1):
    """
    Detect artifact intervals in *signal* using a rolling z-score.

    Parameters
    ----------
    signal        : array-like  – fluorescence values
    time          : array-like  – corresponding time stamps (seconds)
    z_thresh      : float       – z-score threshold (default 4)
    window_s      : float       – rolling window length in seconds (default 10)
    fs            : float|None  – sampling rate; estimated from *time* if None
    min_duration_s: float       – minimum artifact duration to keep (seconds)
    pad_s         : float       – padding added around each artifact (seconds)

    Returns
    -------
    list of (start_s, end_s) tuples
    """
    time = np.asarray(time)
    if fs is None:
        fs = 1.0 / np.median(np.diff(time))
    win = max(int(window_s * fs), 3)
    s = pd.Series(signal)
    roll_mean = s.rolling(win, center=True, min_periods=1).mean()
    roll_std  = s.rolling(win, center=True, min_periods=1).std().replace(0, np.nan)
    z_score   = ((s - roll_mean) / roll_std).abs().fillna(0).values
    flagged   = z_score > z_thresh

    intervals, in_art, start_idx = [], False, 0
    for i, flag in enumerate(flagged):
        if flag and not in_art:
            in_art, start_idx = True, i
        elif not flag and in_art:
            in_art = False
            if time[i - 1] - time[start_idx] >= min_duration_s:
                intervals.append((
                    round(max(time[0],  time[start_idx] - pad_s), 4),
                    round(min(time[-1], time[i - 1]     + pad_s), 4)))
    if in_art and time[-1] - time[start_idx] >= min_duration_s:
        intervals.append((
            round(max(time[0],  time[start_idx] - pad_s), 4),
            round(min(time[-1], time[-1]         + pad_s), 4)))
    return intervals


def merge_intervals(intervals):
    """Merge overlapping / adjacent (start, end) tuples."""
    if not intervals:
        return []
    ivs = sorted(intervals)
    merged = [list(ivs[0])]
    for s, e in ivs[1:]:
        if s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [tuple(iv) for iv in merged]


def parse_intervals(text):
    """Parse a textarea string of 'start, end' lines into a list of tuples."""
    intervals = []
    for line in text.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        try:
            s, e = map(float, line.split(','))
            if s < e:
                intervals.append((s, e))
        except ValueError:
            pass
    return intervals


def remove_and_interpolate(df, intervals, method='linear'):
    """
    Remove artifact samples from *df* (must have 'Time' and 'Data' columns)
    and fill the gaps with *method* interpolation.

    Returns (cleaned_df, n_removed_samples).
    """
    df_c = df.copy()
    n = 0
    for s, e in intervals:
        mask = (df_c['Time'] >= s) & (df_c['Time'] <= e)
        n += mask.sum()
        df_c.loc[mask, 'Data'] = np.nan
    if n > 0:
        df_c['Data'] = df_c['Data'].interpolate(method=method,
                                                 limit_direction='both')
    return df_c, n


# ─────────────────────────────────────────────────────────────────────────────
# Interactive UI
# ─────────────────────────────────────────────────────────────────────────────

class ArtifactUI:
    """
    Self-contained ipywidgets UI for artifact detection and removal.

    Each call to show() creates a brand-new instance with fresh widget
    objects, so on_click handlers are registered exactly once – no stacking.
    """

    def __init__(self, state, plot_window=60, signal_keys=('grabda_raw', 'isos_raw'), save_path=None):
        self.state        = state
        self.plot_window  = plot_window
        self.grabda_key   = signal_keys[0]
        self.isos_key     = signal_keys[1]
        self.save_path    = save_path
        self._orig_grabda = state[self.grabda_key].copy()
        self._orig_isos   = state[self.isos_key].copy()

        # ── Detection controls ──────────────────────────────────────────────
        self.z_slider = widgets.FloatSlider(
            value=4.0, min=2.0, max=15.0, step=0.5,
            description='Z threshold:',
            style={'description_width': '120px'},
            layout=widgets.Layout(width='400px'))

        self.win_slider = widgets.FloatSlider(
            value=10.0, min=1.0, max=60.0, step=1.0,
            description='Window (s):',
            style={'description_width': '120px'},
            layout=widgets.Layout(width='400px'))

        self.min_dur = widgets.FloatText(
            value=0.05, description='Min duration (s):',
            style={'description_width': '140px'},
            layout=widgets.Layout(width='260px'))

        self.pad_w = widgets.FloatText(
            value=0.1, description='Padding (s):',
            style={'description_width': '140px'},
            layout=widgets.Layout(width='260px'))

        self.ch_detect = widgets.RadioButtons(
            options=['GrabDA', 'Isosbestic', 'Both (union, merged)'],
            value='Both (union, merged)', description='Detect on:',
            style={'description_width': '100px'})

        self.btn_detect = widgets.Button(
            description='🔍 Detect Artifacts',
            button_style='info',
            layout=widgets.Layout(width='200px'))

        self.detect_out = widgets.Output()

        # ── Shared intervals textarea ────────────────────────────────────────
        self.intervals_text = widgets.Textarea(
            value='',
            placeholder=(
                'Auto-detected intervals appear here.\n'
                'Or type manually:\n10.5, 12.0\n150.2, 155.8'),
            description='Intervals\n(start, end):',
            layout=widgets.Layout(width='420px', height='160px'))

        # ── Removal controls ─────────────────────────────────────────────────
        self.ch_apply = widgets.RadioButtons(
            options=['Both', 'GrabDA only', 'Isosbestic only'],
            value='Both', description='Apply to:')

        self.interp_sel = widgets.Dropdown(
            options=['linear', 'cubic', 'quadratic', 'nearest', 'akima', 'pchip'],
            value='nearest', description='Interpolation:',
            layout=widgets.Layout(width='280px'))

        self.zoom_start = widgets.FloatText(
            value=0.0, description='Zoom start (s):',
            layout=widgets.Layout(width='220px'))

        self.zoom_end = widgets.FloatText(
            value=60.0, description='Zoom end (s):',
            layout=widgets.Layout(width='220px'))

        self.btn_apply = widgets.Button(
            description='✂ Remove & Interpolate',
            button_style='danger',
            layout=widgets.Layout(width='220px'))

        self.btn_reset = widgets.Button(
            description='↺ Reset to Raw',
            button_style='warning',
            layout=widgets.Layout(width='180px'))

        self.btn_zoom = widgets.Button(
            description='🔍 Preview Zoom',
            button_style='info',
            layout=widgets.Layout(width='180px'))

        self.removal_out = widgets.Output()

        # Register handlers ONCE per instance – no stacking possible
        self.btn_detect.on_click(self._on_detect)
        self.btn_apply.on_click(self._on_apply)
        self.btn_reset.on_click(self._on_reset)
        self.btn_zoom.on_click(self._on_zoom)

    # ── Detection ────────────────────────────────────────────────────────────

    def _on_detect(self, _):
        # ── Guard: ignore clicks from stale/zombie instances ───────────
        global _active_ui
        if self is not _active_ui:
            return

        self.detect_out.clear_output(wait=True)
        with self.detect_out:
            grabda = self.state[self.grabda_key]
            isos   = self.state[self.isos_key]
            t_g    = grabda['Time'].values
            t_i    = isos['Time'].values
            fs_est = 1.0 / np.median(np.diff(t_g))

            kw = dict(
                z_thresh=self.z_slider.value,
                window_s=self.win_slider.value,
                fs=fs_est,
                min_duration_s=self.min_dur.value,
                pad_s=self.pad_w.value)

            if self.ch_detect.value == 'GrabDA':
                detected = detect_artifacts(grabda['Data'].values, t_g, **kw)
            elif self.ch_detect.value == 'Isosbestic':
                detected = detect_artifacts(isos['Data'].values, t_i, **kw)
            else:
                d1 = detect_artifacts(grabda['Data'].values, t_g, **kw)
                d2 = detect_artifacts(isos['Data'].values,   t_i, **kw)
                detected = merge_intervals(d1 + d2)

            print(f'Found {len(detected)} artifact interval(s)  '
                  f'(z > {self.z_slider.value}, window = {self.win_slider.value} s)')

            if detected:
                self.intervals_text.value = '\n'.join(
                    f'{s}, {e}' for s, e in detected)

                fig, axes = plt.subplots(2, 1, figsize=(16, 6), sharex=True)
                for ax, df, label, color in [
                    (axes[0], grabda, 'GrabDA (470 nm)',     'green'),
                    (axes[1], isos,   'Isosbestic (405 nm)', 'purple'),
                ]:
                    ax.plot(df['Time'], df['Data'], lw=0.4, color=color, alpha=0.8)
                    for idx, (s, e) in enumerate(detected):
                        ax.axvspan(s, e, color='red', alpha=0.3,
                                   label='Detected artifact' if idx == 0 else '_')
                    ax.set_ylabel('Fluorescence (a.u.)')
                    ax.set_title(f'{label} — detected artifacts (red)',
                                 fontweight='bold')
                axes[1].set_xlabel('Time (s)')
                axes[0].legend(loc='upper right')
                plt.tight_layout()
                display(fig)
                plt.close(fig)

                print('\nSuggested intervals (pre-filled below):')
                for i, (s, e) in enumerate(detected, 1):
                    print(f'  [{i}]  {s:.4f} – {e:.4f} s  ({e - s:.3f} s)')
            else:
                print('No artifacts detected — try lowering the Z threshold.')

    # ── Removal ──────────────────────────────────────────────────────────────

    def _on_apply(self, _):
        # ── Guard: ignore clicks from stale/zombie instances ───────────
        global _active_ui
        if self is not _active_ui:
            return

        self.removal_out.clear_output(wait=True)
        with self.removal_out:
            ivs = parse_intervals(self.intervals_text.value)
            if not ivs:
                print('⚠ No valid intervals.')
                return
            method = self.interp_sel.value
            print(f'Removing {len(ivs)} interval(s) using "{method}"...')
            if self.ch_apply.value in ('Both', 'GrabDA only'):
                self.state[self.grabda_key], n = remove_and_interpolate(
                    self.state[self.grabda_key], ivs, method)
                print(f'  GrabDA: {n:,} pts removed & interpolated')
            if self.ch_apply.value in ('Both', 'Isosbestic only'):
                self.state[self.isos_key], n = remove_and_interpolate(
                    self.state[self.isos_key], ivs, method)
                print(f'  Isosbestic: {n:,} pts removed & interpolated')
            print('✓ Done')
            self._plot_before_after(ivs)

    def _on_reset(self, _):
        global _active_ui
        if self is not _active_ui: return

        self.removal_out.clear_output(wait=True)
        with self.removal_out:
            self.state[self.grabda_key] = self._orig_grabda.copy()
            self.state[self.isos_key]   = self._orig_isos.copy()
            print('✓ Reset to original raw data')

    def _on_zoom(self, _):
        self.removal_out.clear_output(wait=True)
        with self.removal_out:
            self._plot_before_after(
                parse_intervals(self.intervals_text.value),
                zoom=(self.zoom_start.value, self.zoom_end.value))

    def _plot_before_after(self, intervals, zoom=None):
        t0 = zoom[0] if zoom else 0
        t1 = zoom[1] if zoom else self.state[self.grabda_key]['Time'].max()

        fig, axes = plt.subplots(2, 2, figsize=(16, 7), sharex=True)
        fig.suptitle(f'Artifact Removal  (t = {t0:.1f} – {t1:.1f} s)',
                     fontweight='bold')

        for row, (orig, cleaned, label, color) in enumerate([
            (self._orig_grabda, self.state[self.grabda_key],
             'GrabDA (470 nm)',     'green'),
            (self._orig_isos,   self.state[self.isos_key],
             'Isosbestic (405 nm)', 'purple'),
        ]):
            m = (orig['Time'] >= t0) & (orig['Time'] <= t1)
            axes[row, 0].plot(orig.loc[m, 'Time'],    orig.loc[m, 'Data'],
                              lw=0.6, color=color)
            axes[row, 1].plot(cleaned.loc[m, 'Time'], cleaned.loc[m, 'Data'],
                              lw=0.6, color=color)
            axes[row, 0].set_title(f'BEFORE — {label}', fontweight='bold')
            axes[row, 1].set_title(f'AFTER  — {label}', fontweight='bold')
            for s, e in intervals:
                for ax in axes[row]:
                    ax.axvspan(s, e, color='red', alpha=0.25)

        for ax in axes.flat:
            ax.set_xlabel('Time (s)')
            ax.set_ylabel('Fluorescence (a.u.)')
        plt.tight_layout()
        if hasattr(self, 'save_path') and self.save_path:
            import os
            try:
                os.makedirs(os.path.dirname(self.save_path), exist_ok=True)
                fig.savefig(self.save_path, format='svg', bbox_inches='tight')
                print(f"✓ Saved plot to {self.save_path}")
            except Exception as e:
                print(f"Failed to save plot: {e}")
        display(fig)
        plt.close(fig)

    # ── Layout ───────────────────────────────────────────────────────────────

    def _build_ui(self):
        detect_panel = widgets.VBox([
            widgets.HTML('<b>① Auto-detection parameters</b>'),
            self.z_slider, self.win_slider,
            widgets.HBox([self.min_dur, self.pad_w]),
            self.ch_detect,
            self.btn_detect,
            self.detect_out,
        ])
        removal_panel = widgets.VBox([
            widgets.HTML('<b>② Edit intervals if needed, then apply:</b>'),
            widgets.HBox([self.intervals_text,
                          widgets.VBox([self.ch_apply, self.interp_sel])]),
            widgets.HBox([self.zoom_start, self.zoom_end, self.btn_zoom]),
            widgets.HBox([self.btn_apply, self.btn_reset]),
            self.removal_out,
        ])
        return widgets.VBox([detect_panel, widgets.HTML('<hr>'), removal_panel])

    # ── Teardown ─────────────────────────────────────────────────────────────

    def close(self):
        """Destroy all widgets and deregister on_click handlers."""
        for w in (self.btn_detect, self.btn_apply,
                  self.btn_reset, self.btn_zoom):
            w.close()
        for w in (self.z_slider, self.win_slider, self.min_dur, self.pad_w,
                  self.ch_detect, self.ch_apply, self.interp_sel,
                  self.intervals_text, self.zoom_start, self.zoom_end,
                  self.detect_out, self.removal_out):
            w.close()


# ─────────────────────────────────────────────────────────────────────────────
# Module-level singletons — survive state resets (Setup cell re-runs)
# ─────────────────────────────────────────────────────────────────────────────
_active_ui        = None   # current ArtifactUI instance
_active_container = None   # the one VBox ever display()-ed


# ─────────────────────────────────────────────────────────────────────────────
# Public entry point
# ─────────────────────────────────────────────────────────────────────────────

def show(state, plot_window=60, signal_keys=('grabda_raw', 'isos_raw'), save_path=None):
    """
    Create a fresh ArtifactUI and display it.

    Call this from the notebook cell:
        artifact_ui.show(state, plot_window=PLOT_WINDOW, signal_keys=('grabda_down', 'isos_down'), save_path=...)

    Tracks the active container and UI instance at *module level*, so the
    old widgets are properly closed even when ``state`` has been reset by
    re-running the Setup cell.  ``display()`` is called at most once per
    kernel lifetime — no widget accumulation is possible.
    """
    global _active_ui, _active_container

    # ── NUCLEAR CLEANUP: Kill all stale/zombie "Detect Artifacts" buttons ──
    # This handles instances from before the fix (where reload() didn't update them)
    try:
        # Access the global widget registry safely
        registry = getattr(widgets.Widget, 'widgets', {})
        for w in list(registry.values()):
            if getattr(w, 'description', '') == '🔍 Detect Artifacts':
                w.close()
    except Exception:
        pass

    # ── Close the previous UI (deregisters all on_click handlers) ────────
    if _active_ui is not None:
        _active_ui.close()

    # ── Close / reuse the one-time container ─────────────────────────────
    first_time = _active_container is None
    if first_time:
        _active_container = widgets.VBox()

    # ── Build fresh UI and swap into the container ───────────────────────
    _active_ui = ArtifactUI(state, plot_window=plot_window, signal_keys=signal_keys, save_path=save_path)
    _active_container.children = [_active_ui._build_ui()]

    # ── Only display() on the very first call ────────────────────────────
    if first_time:
        display(_active_container)
