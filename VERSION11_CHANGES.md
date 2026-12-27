# Version 11 — Stable Wednesday lesson progression

## Instructor-reported issue

In Week 1, changing the numerical variable in a later guided step unexpectedly sent the class back to the first step. The same reset logic was used in other data-based weeks.

## Corrections

- The Wednesday progression no longer treats a different numerical variable as a new exercise. Changing a variable, scenario, chart type, probability input, sampling parameter, or statistical question **stays on the current step**.
- A changed selection hides only the *current* step's outdated calculation. Click **Calculate and explain** to reveal its updated result; **Complete this step** then advances one step.
- Only deliberate navigation via **Previous step** or **Restart this analysis** changes the step backward. Selecting a different dataset pauses the analysis until **Use this dataset** is clicked; confirming it starts a fresh analysis with the new dataset.
- In Weeks 1–2 and 11–14, related choices (grouping variable, second measurement, correlation partner, regression predictors) are checked against the newly chosen response, preventing invalid same-variable comparisons or duplicate data columns. This also resolves a newly discovered Week 13 regression chart error.
- If the inputs for the final step change after a lab was marked complete, the finish status is cleared without moving the student to an earlier step. The student recalculates the final result and finishes again.
- The original weekly Motivation, Learning Outcomes, Weekly Activities, What We Learned Today, Wrap-Up, and three Friday group-assignment tabs are unchanged.

## Verification

- Existing tests plus regression tests for changing selections while on later steps: **89 passed**.
- Offline interface routes: **111 passed**.
- Python source compiled successfully; no real Streamlit browser session was available in this environment. Please test locally before classroom rollout.

## Run

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Quick check

1. Open Week 1 and complete Today’s Class.
2. Select a dataset → **Use this dataset** → preview → **Start guided calculations**.
3. Calculate and finish Step 1. On Step 2 select a different numerical variable; check that it **still says Step 2 of 4**.
4. Click **Calculate and explain** and **Complete this step**. On Steps 3 and 4 try switching chart types; the step number must not jump backwards.
5. Repeat a variable change on a later step in Weeks 2, 7, 9–14 and a scenario change on Weeks 3–6.
6. **Previous step** should be the only ordinary way to revisit a prior step. Confirming a genuinely different dataset intentionally begins a new analysis.
