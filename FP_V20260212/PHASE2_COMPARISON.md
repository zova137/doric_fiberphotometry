# Phase 2 Comparison: Before vs After

## Code Reduction

### Before (Original Notebook)
**Lines of code: ~150 lines** (50 lines × 3 event types)

```python
# Cell 1: Extract Init events
event_type = 'Init'
Type_events = classified_events_df[classified_events_df['Type'] == event_type]
all_signals = []

for event_idx, (idx, event) in enumerate(Type_events.iterrows(), start=1):
    event_time = event['Time']
    before = event_time - 5
    after = event_time + 5
    
    mask = (signal_df['Time'] >= before) & (signal_df['Time'] <= after)
    event_signal = signal_df[mask].copy()
    
    event_signal['Time'] = event_signal['Time'] - event_time
    event_signal['Event'] = event_idx
    event_signal['Row'] = event_signal.index
    all_signals.append(event_signal)

cut_signals_df_Init = pd.concat(all_signals, ignore_index=True)

# Baseline correction
for event_num in cut_signals_df_Init['Event'].unique():
    event_mask = cut_signals_df_Init['Event'] == event_num
    event_data = cut_signals_df_Init[event_mask]
    
    baseline_mask = (event_data['Time'] >= -4) & (event_data['Time'] <= -2)
    baseline_data = event_data[baseline_mask]['Data']
    baseline_mean = baseline_data.mean()
    
    cut_signals_df_Init.loc[event_mask, 'Data'] = \
        cut_signals_df_Init.loc[event_mask, 'Data'] - baseline_mean

centralized_signals_df_Init = cut_signals_df_Init

# Cell 2: Repeat ENTIRE process for Success (50+ lines)
# Cell 3: Repeat ENTIRE process for Fail (50+ lines)
```

### After (New Module)
**Lines of code: ~3 lines**

```python
from event_processor import extract_all_event_types

# Process all event types in one call!
all_events = extract_all_event_types(signal_df, events_df)

# Access individual event types
centralized_signals_df_Init = all_events['Init']
centralized_signals_df_Success = all_events['Success']
centralized_signals_df_Fail = all_events['Fail']
```

## Benefits

### 1. **Massive Code Reduction**
- Before: 150 lines of duplicate code
- After: 3 lines
- **Reduction: 98%**

### 2. **No More Duplication**
- Before: Same logic repeated 3 times
- After: Single implementation, used 3 times

### 3. **Easy to Modify**
- Before: Change in 3 places to update logic
- After: Change once in event_processor.py

### 4. **Better Error Handling**
- Before: Silent failures possible
- After: Clear error messages and validation

### 5. **Self-Documenting**
- Before: Logic scattered across cells
- After: Docstrings explain every function

### 6. **Testable**
- Before: Hard to test individual pieces
- After: Each function independently testable

### 7. **Configurable**
- Before: Hardcoded time windows
- After: Uses configuration + allows overrides

## Function Examples

### Extract Events
```python
processor = EventProcessor()

# Extract with custom time windows
signals = processor.extract_event_signals(
    signal_df, events_df, 'Init',
    time_before=4,  # Configurable!
    time_after=6
)
```

### Apply Baseline Correction
```python
# Use default baseline window from config
centered = processor.centralize_signals(signals)

# Or specify custom window
centered = processor.centralize_signals(
    signals, 
    baseline_window=(-3, -1)  # Custom window
)
```

### Complete Pipeline
```python
# One-liner for complete processing
init_data = processor.process_event_type(
    signal_df, events_df, 'Init'
)
```

## Verification

Run `test_phase2.ipynb` to verify:
1. Signal extraction works correctly
2. Baseline correction produces expected results
3. Batch processing handles all event types
4. Results match original notebook (when using same data)

## Next Phase

Phase 3 will apply the same approach to **plotting**, reducing another ~200 lines of duplicate code!
