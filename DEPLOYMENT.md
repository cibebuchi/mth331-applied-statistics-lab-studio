# Deploy MATH 331 Statistical Lab Studio V6

1. Extract the ZIP so `app.py` and `requirements.txt` are in the same project folder.
2. On Windows, open **Command Prompt** in that folder and run:

   ```bat
   py -m pip install -r requirements.txt
   py -m streamlit run app.py
   ```

3. Open the browser URL displayed by Streamlit, normally `http://localhost:8501`.
4. Create a **new** public/private repository for MATH 331. Do not overwrite the MATH 490 source project.
5. Upload this project's files and folders to the repository's root. Deploy it with Streamlit Community Cloud using `app.py` as the entry point.
6. After deployment, carry out the live testing checklist below.

## Live browser checklist

- Week 1: switch between built-in datasets; inspect several numerical variables and categories; verify bar, pie, histogram, boxplot and scatterplot; download both figures and tables.
- Week 2: select data, calculate descriptive statistics and edit the two example classes. Confirm their default means match and Class B has a larger standard deviation. Check the boxplot and chart download.
- Week 3: change all four two-way table counts, compare joint and both conditional probabilities, adjust coin success probability and trial count, and inspect the FULL cumulative chart.
- Week 4: select the workshop-attendance example, edit the two-way table, confirm the reversed conditional probability, and calculate expected value and variance.
- Week 5: select Binomial, Poisson and Compare. Try Exactly, At least and At most, and verify that x and y axes describe the right quantities.
- Week 6: choose below, above and between normal thresholds; test Exponential Within and After. Verify waiting-time units and assumptions.
- Week 7: compare small and large sample sizes.
- Week 9: compare t-based and known-standard-deviation z intervals; run bootstrapping.
- Week 10: run t and z examples and inspect reference-tail plots.
- Week 11: run independent and paired examples; edit paired lists.
- Week 12: select two numerical variables and compare another pair.
- Week 13: compare a single predictor with two predictors, inspect residual and fitted plots.
- Week 14: run ANOVA and process-control examples, including control limits.
- Weeks 8 and 15: review questions and check explanations.
- In **Group Assignment**, confirm no prewritten written conclusion is shown; complete **My Notebook** and export.
- Use both desktop and mobile browsers and confirm figures do not become unreadable.

## Test suite

On a development computer with installed dependencies:

```bat
py -m pytest -q tests/test_statistics.py tests/test_question_engine_v3.py
py tests/smoke_ui_offline.py
```

The offline UI test uses a lightweight Streamlit stand-in. It validates code paths but cannot verify true browser rendering or browser-specific control behavior.
