# MTH 331 Lab Studio — Version 12 validation

- 96 unit / regression tests passed (`python -m pytest -q`).
- 111 offline Streamlit screen-path checks passed (`python tests/smoke_ui_offline.py`).
- Direct offline navigation click checks passed (`python tests/smoke_navigation_v12.py`): Group Assignment accessible before any Wednesday completion; previously unlocked pages can be revisited; independent study switches back to class sequence when a class button is clicked.
- Week 1 guided calculations: five steps including numerical values by category with boxplot and mean bar chart.
- Week 1 grouped research: individual assignment parts do not require repeating the whole Wednesday lab.
- No live-browser Streamlit test was conducted in this build environment. A classroom smoke test is still recommended.


## Version 13 revalidation

- 103 automated Python tests passed.
- 111 offline UI paths passed.
- New click-flow test: select and confirm data, run different numeric-variable analyses, save distribution and boxplot figures without an A/B/C/D task selector.
- PPTX integration check: generated presentation reopens and includes both saved figures.
- Streamlit was not installed in the test environment; actual browser testing remains necessary.


## Version 14 validation

- **112 Python tests passed** (`python -m pytest -q`).
- **111 offline Streamlit screen paths passed** (`python tests/smoke_ui_offline.py`).
- Independent question click tests completed six Bayes questions, six binomial/Poisson questions, and six normal/exponential questions, saved as separate notebook entries.
- The original slide example returned 40%; impossible conditional probability inputs were rejected.
- Week 5's final Wednesday reveal displayed the binomial/Poisson formula comparison table, without a probability chart.
- The editable PowerPoint was generated and reopened using saved Week 4 question results.
- No live-browser Streamlit test was conducted because Streamlit is not installed here.
