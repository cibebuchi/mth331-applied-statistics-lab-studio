# Version 10 — Dataset preview and reliable calculation buttons

**Issue reproduced from the instructor’s Week 1 screenshot:** the app skipped dataset confirmation and data preview; clicking **Calculate and explain** appeared to do nothing.

## Root cause and corrections

- The old result fingerprint included `guided_reveal_<week>_<mode>` itself. Pressing Calculate changed that state and automatically invalidated the result on the next Streamlit rerun. Now only genuine input widgets are included in the fingerprint, not any internal reveal, completion, download, or navigation controls.
- All data-based guided labs now require **Choose a dataset → Use this dataset → Inspect the data and variable descriptions → Start guided calculations → Calculate and explain → Complete this step**.
- The initial preview includes 25 observations, human-readable column headers, variable types and missing-value counts; a button downloads the complete selected CSV. The preview stays available in an expander during the lab.
- Changing datasets locks the current calculation, clears progress for that analysis, and requires confirming the new dataset before continuing.
- The same dataset-confirmation workflow is used for data-based group analysis; probability/distribution labs do not require arbitrary datasets.
- The V6/V9 weekly introduction, full 15-week topic sequence, review sections and three group assignment tabs are preserved unchanged.

## Verification

- Automated statistics and app-structure tests run with `PYTHONPATH=. pytest -q`.
- New click-simulation tests cover Use this dataset, dataset preview, Start guided calculations, Calculate and explain, completing steps, changing datasets, group dataset confirmation, and calculation results across all 13 non-revision weeks.
- Separate offline screen-path checks cover 111 routes.
- Live Streamlit browser testing was not possible in the packaging environment because Streamlit was not installed and external installation was unavailable. Test once on the instructor’s running Streamlit installation before using it with students.
