# MTH 331 Applied Statistics Lab Studio — V8

**Morgan State University · Created by Chibuike C. Ibebuchi, PhD · © 2027**

## Instructor's actual teaching plan

- **Monday (outside the app):** Teach the topic using the professor's lecture slides only. The app does not schedule or replace Monday lectures.
- **Wednesday (inside the app):** Begin each instructional week with guided, instructor-paced calculations and interpretation. Select a variable or scenario, press **Calculate & Explain**, view formulas, results and relevant plots, then press **Complete this step**. Mark **Finish Wednesday Lab** after the final step to unlock the review. The app then leads through **What We Learned Today** and **Wrap-Up**.
- **Friday (one group assignment):** Each group works on one coordinated research question with several distinguishable analytical parts. No role-to-student or group-size assignment is performed inside the app. The professor decides who handles which part and how presentation time is allocated. Groups document and compare findings and download an editable PowerPoint for Friday.

**Important:** Keep the original 15-week app topic order. Use PDF and PowerPoint slides only to improve academic content; ignore conflicting PDF week labels.

## Group assignment: the three tabs

1. **Group research task** — a single research question, a required introduction, week-specific analysis parts and a group comparison/conclusion. Tasks are labeled by *analysis* rather than by students. Each requires calculation, formula, interpretation or figures as appropriate.
2. **Group calculations and plots** — select an analysis question and work through the guided calculator. The app saves distinct evidence per question, variable, dataset and step. Groups may repeat a question or switch variables without having previous calculations overwritten.
3. **Group notebook and Friday slides** — explain the results in plain language, document methods and limitations, and download a Markdown notebook, a restorable JSON backup (including exported chart data), a ZIP of available charts and an editable PowerPoint with saved results and figures.

The group assignment is intended for **one collective submission**. It does not assign students or speaking roles. The app does **not** submit notebooks or presentations to Canvas. Work exists in the browser session, so students must download their backup, notebook and presentation before leaving.

## Statistics included

The week order is unchanged: data and charts (1); descriptive statistics (2); probability and simulation (3); Bayes (4); binomial and Poisson (5); normal and exponential (6); sampling distributions/CLT (7); midterm review (8); confidence intervals (9); hypotheses (10); paired/independent tests (11); correlation measures and fitted plots (12); simple/multiple regression (13); ANOVA (14); final review (15).

Most topics support input choice, stepwise explanation and chart downloads. Some analyses are intentionally introductory demonstrations; they do not replace checking statistical assumptions, evaluating data provenance or writing a meaningful group explanation. The optional original V6 exercises remain accessible on Wednesday.

## Running locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Automated tests check numerical teaching examples and parts of the application, but the full graphical Streamlit experience has not been end-to-end tested in a browser in this environment. Test deployment in the intended classroom setting before use.
