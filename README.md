# MTH 331 — Applied Statistics Lab Studio (Version 14)

Morgan State University • Created by Chibuike C. Ibebuchi, PhD • © 2027

## Weekly sequence (restored from Version 6)

When an instructional week is selected, the application opens **Today’s Class**, not the calculations. Its three tabs present **Motivation**, **Learning Outcomes**, and **Weekly Activities**. After reading the opening, click **Complete and continue to Wednesday Lab**. In data-driven weeks, choose a dataset and click **Use this dataset**. The data preview shows the first 25 rows, human-readable variable names, types and missing-value counts. Click **Start guided calculations** before choosing variables and revealing individual calculations. The answer, formula, explanation, and chart stay hidden until **Calculate and explain** is pressed. Students complete the Wednesday activity, then continue through **What We Learned Today**, **Wrap-Up**, and **Group Assignment**.

Monday lectures continue to use the instructor’s slides; this app does not replace them. The short weekly motivation and learning goals within the app are intentionally preserved as the introduction to the practical work.

The Group Assignment has three tabs: one key research question and concise numbered tasks; calculations and figures; and a notebook with editable PowerPoint output. Week 1 group analysis lets students independently calculate mean and median and make category graphs without going through a mandatory sequence. The instructor determines which members work on each part. Group downloads do not submit anything to Canvas.

Dataset selectors, variables, displayed data tables and chart axes use descriptive English labels, such as “Examination score,” rather than internal CSV field names. Underlying data column names are preserved for calculations and exports where required for compatibility.

The original **15-week topic sequence** is unchanged; numbers from external slide decks or PDFs do not override it. Exam Practice and Learning Library remain accessible at any time. Weeks 8 and 15 are revision weeks.

## Install and run

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Changing a variable, chart type, statistical scenario, or calculation input while teaching keeps the student on the current step. Only **Calculate and explain** needs to be pressed again for an updated result; a change of data is a separate analysis and requires **Use this dataset** confirmation.

A live browser walk-through is recommended before deploying the app to students. See `VERSION11_CHANGES.md` for the bug fix, student workflow, and validation notes.


## Version 12 changes
Each unlocked class section can be revisited using its sidebar button. Group Assignment is always accessible without completing Wednesday. Week 1 now includes group numerical comparisons (side-by-side boxplot or group-mean bar chart), while leaving population and sampling for later weeks and scatterplots for Week 12. Optional class practice contains no more than three short questions.

## Version 13: streamlined group assignments

Friday Group Assignment has one main research question and three or four numbered tasks per teaching week. The A/B/C/D task selector has been removed. Week 1 has independent buttons for dataset description, means and medians with a histogram, group distribution charts, and side-by-side boxplots. Results from several variables are saved together. See `VERSION13_CHANGES.md`.


## Version 14: simpler probability questions and model comparisons

Week 4 Wednesday uses the lecture-slide form of Bayes' theorem, **P(A | B) = P(B | A) P(A) / P(B)**, without introducing a separate false-positive probability field. Week 5 Wednesday ends with a text-and-table comparison of binomial and Poisson questions, parameters, assumptions, and formulas (not a second Poisson graph).

The Group Assignment for Weeks 4, 5 and 6 now has six explicitly written, independently selectable questions with their own Calculate buttons. Each answer saves its exact question, formula, parameters, result and interpretation prompt for inclusion in the notebook and Friday PowerPoint. All previously approved Week 1 and Wednesday flows are retained. See `VERSION14_CHANGES.md`.
