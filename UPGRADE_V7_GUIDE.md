# MTH 331 Applied Statistics Lab Studio — classroom progression upgrade

Created by Chibuike C. Ibebuchi, PhD · © 2027

## Weekly classroom sequence

1. **Monday — Today's Class:** motivation, learning outcomes, Monday lecture formulas, and the lab objective. The supplied PowerPoint lectures remain separate teaching resources.
2. **Wednesday — Guided Class Lab:** choose inputs; reveal one calculation at a time; see the formula, numeric answer, interpretation, and available chart. Press **Complete this step** to unlock the next analysis step. The previous-step and reset controls let an instructor repeat a calculation. Under an optional expander, the original V6 exploratory lessons and question banks remain available.
3. **What We Learned Today:** key ideas and limitations appear after the guided lab.
4. **Wrap-Up:** explained check-for-understanding problems.
5. **Friday — Group Assignment:** three tabs: question and speaking roles; group calculations/charts; group notebook and editable PowerPoint export. These tabs are inside the Friday step, not additional navigation modules.

Use the bottom **Mark this section complete** button to advance from one phase to the next. Selecting another instructional week starts at Monday. The Learning Library and Exam Practice can be opened at any time without altering the class sequence.

## Wednesday and group activities

The new `guided_studio.py` covers all teaching weeks: descriptive statistics (1–2); theoretical and simulation-based probability (3); editable prior, likelihood, false-positive rate, and posterior with Bayes' formula (4); binomial/Poisson (5); normal/exponential (6); repeated-sample means and the central limit theorem (7); confidence intervals (9); one-sample t tests (10); paired and Welch tests (11); Pearson/Spearman/Kendall and scatterplots with best-fit line (12); simple and multiple linear regression with R², MAE, and RMSE (13); and one-way ANOVA (14). Weeks 8 and 15 are review weeks.

The guided analyses are *new independent examples* alongside the existing V6 engine. See the original exploratory problems in the optional Wednesday expander. Numerical results and charts are illustrative and require student explanations and checks of statistical assumptions. In-sample regression diagnostics are **not** independent test-set performance.

## Friday outputs

1. Use the **Questions and speaking roles** tab to assign presentations. Prompts are generic enough for groups of different sizes, with special guidance for the Bayes, simulation, correlation and regression topics.
2. Use **Analyze, calculate and plot** to accumulate calculations for your assigned dataset or scenario. Export CSV calculations and PNG plots as needed.
3. Use **Notebook and Friday PowerPoint** to write your own questions, method, results, interpretation, limitations, and conclusion. Export an `.md` notebook, restoreable `.json` backup, and **editable five-slide `.pptx` starter**. Replace placeholders and distribute speaking turns before presenting.

**Important:** This is a local/session-based application; it does not save notebooks to a cloud account, submit anything to Canvas, or guarantee that changes survive a browser restart. Download and retain the files. Charts are one-at-a-time exports; the PowerPoint includes the most recently rendered guided chart, where available.

## Source lecture alignment

The original seven PowerPoint decks cover Week 1 introductory data; Week 2 descriptive statistics; binomial and Poisson; normal and exponential; sampling distributions and CLT; one-sample hypothesis testing; and paired/two-sample hypothesis testing. The supplied PDF lectures also cover elementary probability and Bayes, correlation/association, simple regression, and model accuracy/multiple regression. The new labs connect to these topics.

**Scheduling discrepancy:** The additional PDF lecture series numbers Probability I as Week 2, Bayes as Week 3, Association as Week 4, and Regression as Weeks 5–6. These week numbers conflict with the original V6 app's Week 2 descriptive statistics, Week 3 probability, Week 4 Bayes, Week 12 association, and Week 13 regression. This upgrade **retains the existing V6 15-week week-numbering** so course materials and existing app tests remain stable. Review the final syllabus before deployment if the PDFs reflect a revised teaching order.

## Local setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

The archive contains the entire original application, datasets, statistical engine, lesson bank, tests, and the new `guided_studio.py` and `group_studio.py`. No account is needed for local class use. Use a supported Python version and install the requirements in an environment with access to package repositories.

## Verification

- All 58 existing automated tests passed using `PYTHONPATH=. pytest -q`.
- New modules passed Python compilation.
- A live Streamlit user-interface run could not be completed in the build environment because Streamlit is not installed there and package download access is unavailable. Test the navigation, calculations, chart downloads and PowerPoint button in your final Streamlit deployment before class use.
