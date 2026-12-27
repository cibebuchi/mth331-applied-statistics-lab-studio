# Version 13 — Simpler Friday group research assignments

This release builds directly on Version 12 and preserves its 15-week course sequence, weekly motivations and learning outcomes, sequential Wednesday classes, concise optional practice, and always-available Group Assignment.

## Research question tab

- Shows **one key research question**, **three or four numbered tasks**, and a brief Friday presentation instruction, with no separate A/B/C/D task selectors or repeated opening/comparison checklists.
- Week 1: identify the dataset and variable types; compute mean and median for each numerical variable and examine possible skew; display numerical distributions across categories; compare category groups using boxplots.
- Each other teaching week now has an equally short research brief aligned with its statistics content. The instructor determines which students handle which tasks.
- The research question is prefilled automatically in the Notebook tab, and so appears in the exported PowerPoint.

## Calculations and graphs tab

- Week 1 now uses a **single flexible analysis workspace**. Confirm a dataset and preview it, then independently click buttons for dataset summary, mean and median with a histogram, numerical distribution across categories, and boxplots by category. There is no required order for the four group tasks.
- Students can switch numerical or categorical variables without resetting to earlier calculations. New results from different variables are retained in the group evidence notebook.
- Save/download the category charts and boxplots directly for Friday presentations. The app uses readable field labels rather than underscored CSV column names.
- Weeks 2–14 retain guided calculation actions without an extra A/B/C/D task dropdown; Week 5 and 6 calculations were aligned with the full generic sequence when no scenario is locked.

## Notebook and PowerPoint

- All recorded results and figures remain downloadable. The three main group tabs are unchanged.
- Improved the graph-slide layout to prevent a figure from overlapping its slide description.
- Files must be submitted to Canvas separately. Browser sessions are not permanent storage; students should download notebook backups.

## Validation

- 103 automated tests passed, including new group-workspace click tests, saved evidence from multiple variables, probability/distribution group calculations, and PowerPoint export of two distinct charts.
- 111 offline screen-path checks passed.
- A live Streamlit browser test is still recommended; the build environment does not have Streamlit installed.
