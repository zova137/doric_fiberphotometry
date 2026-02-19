# FP_V20260212 - Modular Fiber Photometry Analysis

## Project Overview

This is a refactored, modular version of the fiber photometry analysis pipeline. The code has been reorganized for better maintainability, ease of understanding, and development.

## Project Structure

```
FP_V20260212/
├── analysis_config.py      # Centralized configuration
├── utils.py                 # File operations and utilities
├── event_processor.py       # [Phase 2] Event extraction and alignment
├── plotter.py               # [Phase 3] Visualization module
├── photometry_stats.py      # [Phase 4] Statistical analysis
├── photometry_pipeline.py   # [Phase 5] Main pipeline orchestration
├── analysis_notebook.ipynb  # [Phase 6] Simplified main notebook
├── test_phase1.ipynb        # Phase 1 tests
├── test_phase2.ipynb        # Phase 2 tests
└── README.md                # This file
```

## Quick Start

### Phase 1 (Current): Configuration and Utilities

1. Open `test_phase1.ipynb` in Jupyter
2. Run all cells to verify setup
3. Review the configuration module

### Key Improvements

#### Before (Old Notebook)
- ~80 cells with lots of repetition
- Parameters hardcoded throughout
- Duplicate code for each event type
- Global variables everywhere
- Difficult to modify

#### After (New Structure)
- ~15 cells with clear organization
- Single configuration file
- Reusable functions for all event types
- Clean data flow
- Easy to customize

## Usage Examples

### Configuration

```python
from analysis_config import AnalysisConfig

# Use default configuration
config = AnalysisConfig()

# Or customize
config = AnalysisConfig(
    y_min=-3,
    y_max=5,
    event_types=('Init', 'Success')  # Only analyze specific events
)
```

### File Operations

```python
import utils
import pandas as pd

# Save DataFrame easily
df = pd.DataFrame({'Time': [0, 1, 2], 'Data': [0.5, 0.6, 0.7]})
utils.save_dataframe(df, './Data', 'results')

# Create output structure
structure = utils.create_output_structure('.', 'experiment_1')
```

## Development Phases

- [x] **Phase 1**: Configuration & Utilities
- [x] **Phase 2**: Event Processing Module
- [x] **Phase 3**: Visualization Module
- [x] **Phase 4**: Statistical Analysis
- [x] **Phase 5**: Pipeline Integration
- [x] **Phase 6**: Final Notebook

Each phase builds on the previous one and includes test notebooks.

## Benefits

### For Analysis
- ✅ Faster to run analyses
- ✅ Consistent results across runs
- ✅ Easy parameter adjustment
- ✅ Clear documentation

### For Development
- ✅ Modular components
- ✅ Reusable code
- ✅ Easy to debug
- ✅ Testable functions

### For Collaboration
- ✅ Clear code structure
- ✅ Self-documenting
- ✅ Easy onboarding
- ✅ Version control friendly

## Testing

Run test notebooks for each phase:
```bash
jupyter notebook test_phase1.ipynb
```

## Configuration Reference

See `analysis_config.py` for all configurable parameters:

- **Plot settings**: y_min, y_max, dpi, format
- **Signal processing**: sampling_rate, smooth_window, cutoff_freq
- **Time windows**: baseline_window, response_window
- **Event types**: Init, Success, Fail
- **Output paths**: Figs directory, Data directory

## Migration from Old Notebook

To migrate your existing analysis:

1. **Phase 1-5**: Test each module individually
2. **Phase 6**: Use new `analysis_notebook.ipynb` with your data
3. **Verify**: Compare results with original notebook
4. **Adopt**: Switch to new structure once validated

## Support

For questions or issues with specific phases:
- Phase 1: Check `test_phase1.ipynb` for examples
- Phases 2-6: Will include dedicated test notebooks

## Contributing

When adding new features:
1. Add configuration to `analysis_config.py`
2. Create reusable functions in appropriate module
3. Add tests to verify functionality
4. Update this README

---

## Current Status: Phase 5 Complete ✓

**Phases 1-5 Complete!** 
- ✓ Configuration & Utilities
- ✓ Event Processing  
- ✓ Visualization Module
- ✓ Statistical Analysis
- ✓ Pipeline Integration

**Ready for Phase 6!** The modular pipeline is complete. Next: Create simplified analysis notebook.
