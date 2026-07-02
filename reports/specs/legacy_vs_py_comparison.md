# Legacy vs Python Spec Summary

Related CSV files:

- [Legacy Tetracorder Spec](legacy_tetracorder_spec.csv)
- [py-tetracorder Spec](py_tetracorder_spec.csv)
- [Legacy vs py Comparison](legacy_vs_py_comparison.csv)

## What changed in this spec pass

- The legacy source mirror inside `py-tetracorder` was expanded from a very small sampled subset to a broad text/command/header mirror.
- The mirror now contains `4,354` source-like files from the sibling `spectroscopy-tetracorder` repository.
- A dedicated `Red-edge Shift` product was added to the Python pipeline and UI to cover a legacy-style vegetation red-edge display that was previously not explicit in the browser workflow.
- The CSV specs now make it possible to trace both systems at the file/function level instead of only comparing user-facing screenshots or README summaries.

## Practical reading guide

- Use `legacy_tetracorder_spec.csv` when you want to know what the original RATFOR/command stack contains.
- Use `py_tetracorder_spec.csv` when you want to know how the Python backend and React UI are modularized today.
- Use `legacy_vs_py_comparison.csv` when you want to answer: "Is this capability present, and if yes, is it implemented the same way or only in a modernized form?"

## Main conclusion

The current Python stack now mirrors the legacy source tree much more faithfully at the documentation/traceability level, and its user-facing workflow covers the major practical capability families that matter for scene analysis:

- scene ingestion
- full-scene mapping
- library search
- group/case reasoning
- fit/depth/fd products
- material-color legends
- red-edge shift visualization
- pixel-level spectral interpretation

The biggest remaining difference is architectural, not purely functional:

- legacy Tetracorder executes as a compiled RATFOR/Fortran/C runtime directed by command/setup files
- `py-tetracorder` executes as a Python-native modular service and browser workspace

This comparison package is intended to make that boundary explicit instead of ambiguous.
