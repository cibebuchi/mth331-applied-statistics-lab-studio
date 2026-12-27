# MTH 331 | Instructor Guide — Version 11

Monday's teaching takes place in the instructor's PowerPoint slides. The app begins each week with its preserved **Today’s Class** introduction (Motivation, Learning Outcomes, Weekly Activities); it is a short orientation for Wednesday, not a replacement for Monday slides.

**Wednesday data-based labs (Weeks 1, 2, 7, 9–14):** Select the instructional week and complete Today’s Class. In Wednesday Lab, (1) select the dataset, (2) click **Use this dataset**, (3) inspect actual rows, variables, and missing values, (4) click **Start guided calculations**, (5) select a numerical variable, (6) click **Calculate and explain** to reveal only that result, formula, interpretation, and chart, and (7) click **Complete this step** to advance. On the last step click **Finish Wednesday Lab**. Changing a numerical variable, chart type, predictor, question, or statistical parameter **does not send students back to an earlier Wednesday step**. It only requires recalculating the current answer. **Previous step** moves backwards deliberately. A different dataset requires clicking **Use this dataset** and starts a fresh analysis only after that confirmation.

**Wednesday chance/distribution labs (Weeks 3–6):** There is no arbitrary CSV requirement: choose the statistical scenario or parameters, then use **Calculate and explain** and **Complete this step** sequentially.

**Friday group work:** The app provides Research Question, Calculations and Graphs, and Notebook and PowerPoint tabs. Students use the same confirm-preview-calculate sequence for datasets, and record separate findings for different questions. The instructor assigns group membership and who handles each analysis part. Downloading a notebook or presentation never submits to Canvas.

**The existing fifteen-week app curriculum is preserved.** The PDF slide week labels do not change it. Independent Learning Library and Exam Practice remain available. Student data are processed locally in the running Streamlit session; use demonstration datasets or anonymized files.

## Starting the app

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

A full live-browser walkthrough is still recommended before class use. See `VERSION11_CHANGES.md`.


## Version 12: weekly navigation and Week 1
The course opens with Today's Class (Motivation, Learning Outcomes, Weekly Activities). The Wednesday sequence unlocks subsequent review sections as it is completed. Unlocked sections remain clickable in the sidebar for revisiting, including after reaching Wrap-Up. The Group Assignment link is always open independently of class progression for each teaching week; it does not force groups to replay Wednesday. Week 1 group parts present only the calculation(s) relevant to that question.

Week 1 now has five guided steps: inspect data; numerical summary; categorical frequency graph; numerical histogram/boxplot; compare numerical measurements across categories with a boxplot or mean-bar chart. Population/sample and scatterplots are deferred to later weeks. Optional class practice consists of three brief multiple-choice questions and does not reload data.

## Version 13 — Group task presentation

Friday instructions are now one short key question plus three or four numbered tasks for each teaching week. No A/B/C/D selectors. In Week 1, members can independently select variables and perform the specific mean/median, category distribution, or boxplot analysis needed for their assigned part. Their saved evidence accumulates in one group notebook and PowerPoint. Wednesday instruction remains sequential, and Friday assignments remain open without requiring Wednesday completion. The instructor determines group membership and task allocation outside the app.


## Version 14: Weeks 4–6

Use the Bayes example from your slides: P(A)=0.20, P(B | A)=0.60, P(B)=0.30, and P(A | B)=0.40. Wednesday reveals the starting probability, conditional probability, overall evidence probability, substitution, and updated answer one step at a time.

In Week 5 Wednesday, the final step is a clear non-graphical comparison: fixed independent yes/no attempts vs. counts in a stated interval, n and p vs. lambda, assumptions and formulas.

On Fridays, choose any of six practical questions in Weeks 4, 5 and 6. No artificial assignment-part sequence. Students can choose which model fits, calculate, explain and save their own assigned question. All completed questions are collected in the group notebook and included in the PowerPoint. Your role is to decide group membership and which student handles each part.
