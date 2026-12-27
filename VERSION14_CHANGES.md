# Version 14 — Clear Bayes, Binomial and Poisson Teaching and Friday Research

## Changes

- **Week 4 Wednesday:** Simplified Bayes' theorem to the same notation as the uploaded lecture slide: P(A | B) = P(B | A) P(A) / P(B). Separate prior, likelihood and overall evidence probability fields, progressive substitution and interpretation, no chart. Worked spam example: 0.20, 0.60 and 0.30 gives 0.40.
- **Week 5 Wednesday:** Final comparison is now a table and two formulas: how binomial counts fixed-trial successes, while Poisson counts events per time/space interval. The previous repeated Poisson graph was removed from this step; earlier model graphs remain available.
- **Week 4 Friday:** Six short, independent Bayes questions with real-world scenarios. Students may solve any question without completing other students' questions first.
- **Week 5 Friday:** Six clearly stated practical questions (3 binomial, 3 Poisson) requiring identification of model, parameters, formula, numerical calculation, interpretation and final group comparison. Includes exactly/at most/at least forms.
- **Week 6 Friday:** Six parallel normal/exponential questions, with direct selection and explained calculations instead of replaying Wednesday's sequential lab.
- **Saved group work:** Separate entries for each numbered question. Formula and question now included in notebook and editable PowerPoint slides. No changes to the three primary group tabs.
- Preserved Week 1–3, 7–15 lessons, motivation openings, unlocked navigation, independent Friday access, and the original 15-week order.

## Check locally

1. Run `python -m pip install -r requirements.txt` and `python -m streamlit run app.py`.
2. Week 4 Wednesday: select Email spam, enter 0.20, 0.60 and 0.30; click through and obtain 40%.
3. Week 5 Wednesday: advance to final comparison and check that both definitions/formulas appear without a graph.
4. Weeks 4, 5 or 6 Group Assignment: directly choose Question 1, calculate; then Question 6, calculate. Open the notebook and check both results; export PowerPoint.

## Validation

112 automated tests; 111 offline screen checks. A real Streamlit browser walkthrough remains to be done on the instructor's machine.
