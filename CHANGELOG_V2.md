# Version 2: Stronger, simpler weekly lab experience

## Course-level changes
- Replaced the lesson-page “Wednesday: instructor steps” checklist with three concrete learning outcomes and a group take-home assignment for each week.
- Removed instructor-checklist fields from the weekly content definitions.
- Preserved all 15 weeks and the distinction between 13 lab weeks and two revision weeks.
- Preserved 10 explained practice questions for each ordinary week and 50 each for midterm/final review.

## Week 1 redesign
- Browse dataset rows and classify variables as numerical, categorical, or identifiers.
- Select up to four numerical measurements for one descriptive-statistics table.
- Count categories and display their percentage share.
- Compare mean, median and standard deviation of measurements across categories.
- Select from histogram, boxplot, bar chart, pie chart, scatterplot, grouped boxplots, or average-by-category chart.
- Download tables, datasets, and each selected chart.
- Compare more figures in the optional section to support a full 50-minute class.

## Broader weekly audit and upgrades
- Applied human-readable variable labels and chart titles throughout the application, instead of exposing underscore-style field names in controls.
- Added a dataset selector for instructor labs as well as student assignments, including method-appropriate real and simulated options.
- Clarified that group datasets are not preassigned by the app.
- Improved Week 2 central tendency, variation, multi-variable comparison and group exploration.
- Added joint probability display and optional expectation/variance extension to Week 4.
- Made both binomial and Poisson distributions visible in Week 5.
- Added the exponential waiting-time plot to Week 6.
- Added predicted-versus-observed visualization to Week 13.
- Fixed group-variable recognition and offered both manufacturing practice datasets in Week 14.
- Added a large-upload guard for computational safety.
- Updated instructor, student, and deployment guidance.

## Validation
- 13 statistical and course-data tests passed.
- 111 offline UI path exercises passed, including alternate Week 1 plot choices, independent-sample tests and manufacturing controls.
- Python compilation succeeded for the application and its helper modules.
- **Limitation:** Streamlit was not available for a live browser-based run in this environment. Test the deployed app in a browser before using it with students.
