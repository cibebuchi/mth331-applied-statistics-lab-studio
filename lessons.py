"""MATH 331 Spring 2027 teaching plan. Content is editable by the instructor."""
WEEKS = {
1: dict(title='Introduction to Applied Statistics, Data Types, and Visualization', demo='student_demo', assignment='student_assignment', aim='Identify observations and variables, then choose suitable graphs for categories, numerical measurements, and comparisons across groups.', task='Choose a dataset. Identify one category and one numerical variable. Create two suitable charts and explain what they show.', terms=['observation','variable','categorical data','numerical data','bar chart','boxplot'], formulas=[], prompt='How do you distinguish a categorical variable from a numerical variable?', friday='Instructor shows how to communicate a data result; form groups A–F.'),
2: dict(title='Descriptive Statistics: Mean, Median, Variance, and Standard Deviation',demo='student_demo',assignment='student_assignment',aim='Calculate measures of center and spread and interpret differences in the scores.',task='Choose two numerical variables or two groups. Report their averages and standard deviations, draw a histogram or boxplot, and explain the differences.',terms=['mean','median','mode','range','sample variance','sample standard deviation'],formulas=[r'\bar{x}=\frac{\sum_{i=1}^n x_i}{n}',r's^2=\frac{\sum_{i=1}^n(x_i-\bar{x})^2}{n-1}',r's=\sqrt{s^2}'],prompt='Which sample has more consistent scores? Explain using its standard deviation.',friday='Groups A and B: Compare the center and spread of the student scores.'),
3: dict(title='Probability I: Random Experiments, Sample Spaces, Events, and Probability Rules',demo=None,assignment=None,aim='Solve joint and conditional probabilities from a two-way table, then compare cumulative experimental and theoretical probabilities.',task='Calculate joint and conditional probabilities from your assigned table. Then run a coin simulation and explain the graph.',terms=['random experiment','outcome','sample space','event','theoretical probability','experimental probability'],formulas=[r'P(A)=\frac{\text{favorable outcomes}}{\text{equally likely outcomes}}'],prompt='Why can the observed probability differ from the theoretical probability?',friday='Groups C and D: Explain coin or dice simulation results.'),
4: dict(title='Probability II: Conditional Probability, Bayes’ Theorem, Random Variables, Expectation, and Variance',demo='purchase_demo',assignment='purchase_assignment',aim='Calculate probability after conditioning on another event, and explain Bayes’ theorem.',task='Use P(A), P(B | A) and P(B) in Bayes’ theorem, then explain how the new evidence changes the starting probability.',terms=['joint probability','conditional probability','independence','Bayes theorem','random variable','expected value'],formulas=[r'P(A\mid B)=\frac{P(A\cap B)}{P(B)}',r'P(A\mid B)=\frac{P(B\mid A)P(A)}{P(B)}'],prompt='If 20% of emails are spam, 60% of spam emails contain “discount”, and 30% of all emails contain “discount”, what is P(spam | “discount”)?',friday='Groups E and F: Interpret conditional probability and Bayes’ theorem.'),
5: dict(title='Discrete Probability Distributions: Binomial and Poisson',demo=None,assignment=None,aim='Use the binomial model for fixed independent trials and Poisson for counts within an interval.',task='Solve everyday binomial and Poisson questions, identify the correct formula and parameters, and explain when each model is appropriate.',terms=['discrete random variable','trial','success','binomial distribution','Poisson distribution','expected count'],formulas=[r'P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}',r'P(X=k)=\frac{e^{-\lambda}\lambda^k}{k!}'],prompt='Which distribution would you use for 4 successes in 10 trials? For calls arriving in an hour?',friday='Groups A and B: Compare binomial and Poisson probabilities.'),
6: dict(title='Continuous Probability Distributions: Normal and Exponential',demo='student_demo',assignment='student_assignment',aim='Interpret normal-curve areas, z-scores and exponential waiting-time probabilities.',task='Answer one normal-probability question and one waiting-time question. Explain which model fits each question.',terms=['continuous variable','normal distribution','mean','standard deviation','z-score','exponential distribution'],formulas=[r'z=\frac{x-\mu}{\sigma}',r'P(T\le t)=1-e^{-\lambda t}'],prompt='What does a positive z-score mean? What is the chance of waiting at most t minutes?',friday='Groups C and D: Explain normal and exponential probability results.'),
7: dict(title='Sampling Distributions and the Central Limit Theorem',demo='student_demo',assignment='student_assignment',aim='Show that sample averages vary and their spread decreases as sample size increases.',task='Compare sample means for two sample sizes. Report their standard errors and explain which averages vary less.',terms=['sample mean','sampling distribution','sampling variability','standard error','central limit theorem','sample size'],formulas=[r'SE(\bar X)=\frac{\sigma}{\sqrt{n}}'],prompt='Why do sample means vary even if the population has not changed?',friday='Groups E and F: Explain sampling distributions and standard error.'),
8: dict(title='Midterm Revision and Examination',demo=None,assignment=None,aim='Review and practice topics from Weeks 1–7.',task='Complete the midterm practice questions. Review any answers you missed.',terms=['revision','interpretation'],formulas=[],prompt='Which topic from Weeks 1–7 needs more practice?',friday='Midterm examination or assessment activity, subject to the official calendar.'),
9: dict(title='Statistical Estimation, Confidence Intervals, and Bootstrapping',demo='student_demo',assignment='student_assignment',aim='Estimate a population mean and quantify uncertainty using t-intervals and bootstrap resampling.',task='Calculate a confidence interval and a bootstrap interval for an assigned sample. Explain what the intervals mean.',terms=['parameter','point estimate','confidence interval','standard error','bootstrap sample','bootstrap interval'],formulas=[r'\bar{x}\pm t^*_{n-1}\frac{s}{\sqrt{n}}'],prompt='Why does an interval contain more information than a single estimated mean?',friday='Groups A and B: Present confidence intervals and bootstrap results.'),
10: dict(title='Hypothesis Testing I: One-Sample Tests',demo='student_demo',assignment='student_assignment',aim='Test whether a population mean differs from a stated reference value.',task='Test a claim about an average. Report the test statistic, p-value and your conclusion.',terms=['null hypothesis','alternative hypothesis','test statistic','p-value','significance level','degrees of freedom'],formulas=[r't=\frac{\bar{x}-\mu_0}{s/\sqrt{n}}'],prompt='What does a p-value smaller than 0.05 mean?',friday='Groups C and D: Present a one-sample hypothesis test.'),
11: dict(title='Hypothesis Testing II: Independent Two-Sample and Paired Tests',demo='paired_demo',assignment='paired_assignment',aim='Distinguish independent groups from paired measurements and select the appropriate test.',task='Choose the correct test for your assigned data. Report the difference, p-value and conclusion.',terms=['independent samples','paired samples','Welch t-test','paired t-test','mean difference','degrees of freedom'],formulas=[r't=\frac{\bar d}{s_d/\sqrt n}',r'df_{\mathrm{paired}}=n-1'],prompt='Why is a before-and-after test usually paired?',friday='Groups E and F: Explain independent versus paired testing.'),
12: dict(title='Association and Relationships in Data',demo='iris_real',assignment='wine_real',aim='Interpret scatterplots and Pearson correlations without claiming causation.',task='Select two numerical variables. Plot them, calculate their correlation and explain the relationship.',terms=['association','scatterplot','Pearson correlation','positive relationship','negative relationship','causation'],formulas=[r'-1\le r\le 1'],prompt='What does a negative correlation mean? Does it establish causation?',friday='Groups A and B: Interpret correlation and scatterplots.'),
13: dict(title='Simple and Multiple Linear Regression, Model Accuracy, and Assumptions',demo='bike_demo',assignment='bike_assignment',aim='Fit a line, interpret coefficients and inspect prediction errors.',task='Predict a numerical outcome using one or two variables. Explain the slopes, fitted results and residuals.',terms=['response variable','predictor','intercept','slope','residual','R-squared'],formulas=[r'\hat y=b_0+b_1x',r'e_i=y_i-\hat y_i'],prompt='What does the slope tell us about the relationship in the observed data?',friday='Groups C and D: Present and interpret regression results.'),
14: dict(title='Analysis of Variance and Statistical Quality Control',demo='iris_real',assignment='wine_real',aim='Compare three group means and interpret an introductory control chart.',task='Compare at least three groups using ANOVA. Then create a manufacturing control chart and explain unusual points.',terms=['ANOVA','between-group variation','within-group variation','F statistic','control chart','control limits'],formulas=[r'F=\frac{MS_{\mathrm{between}}}{MS_{\mathrm{within}}}'],prompt='What does a significant ANOVA indicate? What does a point beyond a control limit suggest?',friday='Groups E and F: Present ANOVA and process-control interpretations.'),
15: dict(title='Final Revision and Student Presentations',demo=None,assignment=None,aim='Review and connect statistical ideas from the full course.',task='Complete final revision questions and review topics you find difficult.',terms=['review','interpretation'],formulas=[],prompt='Which statistical method would you use for each practical question?',friday='Final review and examination preparation; final exam is separately scheduled.')
}

GLOSSARY = {
'bar chart':'A graph using separate bars to compare counts, or averages when the axis clearly says so.',
'boxplot':'A graph showing the median, middle half and spread of a numerical variable; several boxes can compare categories.',
'population':'The entire group about which a statistical question is asked.',
'sample':'A smaller set of observations selected from a population.',
'observation':'One measured row or case in a dataset.',
'variable':'A recorded property that may change from one observation to another.',
'categorical data':'Values describing groups, such as major or region.',
'numerical data':'Values representing quantities, such as a score or height.',
'mean':'Arithmetic average: sum of values divided by their count.',
'median':'Middle value after sorting the numbers.',
'mode':'A value occurring most frequently in the dataset.',
'range':'Largest value minus smallest value.',
'sample variance':'Average squared distance from the sample mean, with divisor n−1.',
'sample standard deviation':'Square root of sample variance; spread measured in original units.',
'random experiment':'Repeatable procedure with an outcome that is uncertain beforehand.',
'outcome':'One possible result of an experiment.',
'sample space':'Collection of all possible results of an experiment.',
'event':'One or more outcomes whose probability is of interest.',
'theoretical probability':'Probability calculated from the assumed mathematical model.',
'experimental probability':'Proportion of trials on which an event occurred.',
'joint probability':'Probability of two events happening together.',
'conditional probability':'Probability of an event given that another event has occurred.',
'independence':'Knowing one event occurs does not change the probability of the other.',
'Bayes theorem':'Rule for reversing conditional probability using prior probabilities.',
'random variable':'Numerical value assigned to each possible result of a random experiment.',
'expected value':'Long-run probability-weighted average of a random variable.',
'discrete random variable':'Random number that takes separate countable values.',
'trial':'One repetition of a random experiment.',
'success':'The particular event being counted in a binomial experiment.',
'binomial distribution':'Probability model for number of successes in independent fixed-number trials.',
'Poisson distribution':'Probability model for event counts within a defined interval when the rate is constant.',
'expected count':'Average number of events expected per interval.',
'continuous variable':'Numerical measurement that can take any value in an interval.',
'normal distribution':'Symmetric bell-shaped probability distribution determined by mean and standard deviation.',
'standard deviation':'Measure of variation expressed in the units of the observations.',
'z-score':'Difference from the mean expressed in standard deviations.',
'exponential distribution':'A probability model for waiting time until the next event at a constant rate.',
'sample mean':'Average calculated from observations in one sample.',
'sampling distribution':'Distribution of a statistic across many possible samples.',
'sampling variability':'Changes in an estimate arising from which observations enter the sample.',
'standard error':'Standard deviation of the sampling distribution of a statistic.',
'central limit theorem':'Under suitable conditions, averages of large random samples are approximately normally distributed.',
'sample size':'Number of observations included in a sample.',
'revision':'Practice and explanation of earlier mathematical topics.',
'interpretation':'Plain-language explanation of what a statistical result means.',
'parameter':'Numerical quantity describing a population, usually unknown.',
'point estimate':'A single-number estimate of a population parameter.',
'confidence interval':'Range computed by a method with a specified long-run coverage rate.',
'bootstrap sample':'Resample of the original sample drawn with replacement.',
'bootstrap interval':'Interval based on the distribution of estimates from many resamples.',
'null hypothesis':'Specific claim assumed in calculating a hypothesis-test p-value.',
'alternative hypothesis':'Competing claim examined by a hypothesis test.',
'test statistic':'Standardized numerical result measuring disagreement with the null hypothesis.',
'p-value':'Probability, if the null hypothesis and model assumptions are true, of obtaining a test statistic as or more extreme.',
'significance level':'Predetermined threshold for rejecting the null hypothesis, often 0.05.',
'degrees of freedom':'Quantity determining which reference distribution is used in many statistical tests.',
'independent samples':'Two groups whose observations are not matched person-by-person.',
'paired samples':'Measurements linked by individual or matched unit, such as before-and-after scores.',
'Welch t-test':'Test for comparing two independent means without assuming equal population variances.',
'paired t-test':'One-sample t-test performed on the differences between paired measurements.',
'mean difference':'Average of the differences between paired measurements or two means.',
'association':'Pattern showing how two variables vary together.',
'scatterplot':'Graph in which each observation appears as a point with x and y coordinates.',
'Pearson correlation':'Number between −1 and 1 describing the strength and direction of a linear association.',
'positive relationship':'Larger values of one variable tend to accompany larger values of another.',
'negative relationship':'Larger values of one variable tend to accompany smaller values of another.',
'causation':'A change in one factor actually produces a change in another.',
'response variable':'Numerical result being explained or predicted by a regression model.',
'predictor':'Variable used to help explain variation in the response.',
'intercept':'Fitted value of the response when predictor variables equal zero.',
'slope':'Estimated change in the response for a one-unit rise in a predictor.',
'residual':'Observed response minus its fitted value.',
'R-squared':'Proportion of observed response variation explained by the fitted model in the data.',
'ANOVA':'Analysis of variance, an F-test comparing means across three or more groups.',
'between-group variation':'Variation of the group means relative to the overall mean.',
'within-group variation':'Variation of observations around their own group means.',
'F statistic':'Ratio of estimated between-group to within-group variation.',
'control chart':'Ordered plot of a process measurement with reference limits.',
'control limits':'Statistical bounds used to detect possible changes in process behavior; not specification limits.',
'review':'Practice session revisiting material learned earlier.'
}

# Each week's four special questions, supplemented with 6 distinct concept questions.
SPECIAL = {
1:[('A row representing one student is called what?',['Observation','Population','Hypothesis','Control limit'],0,'One case or student is one observation.'),('Which display fits major (a category)?',['Bar chart','Histogram of grades','Scatterplot of heights','t-distribution'],0,'Bar charts show the counts of categories.'),('Which display fits numerical test scores?',['Histogram','Pie chart of test values','Contingency table only','Flowchart'],0,'A histogram summarizes a numeric distribution.'),('Which graph best compares exam scores between academic majors?',['Side-by-side boxplots','Scatterplot of heights','Pie chart of each score','Line of time'],0,'Side-by-side boxplots compare a numerical measurement across categories.')],
2:[('For 2, 4, 6, what is the mean?',['4','6','3','12'],0,'(2+4+6)/3=4.'),('What does a larger standard deviation indicate?',['More spread','Higher mean always','More students always','Better grades'],0,'Standard deviation measures dispersion.'),('Why is sample variance divided by n−1?',['To account for estimating the mean','To get a percentage','To calculate the median','To force a value of one'],0,'The sample mean is estimated from the same observations.'),('What is the median of 3, 6, 7?',['6','7','3','16'],0,'After sorting, the middle value is 6.')],
3:[('How many sequences occur in three coin tosses?',['8','3','6','9'],0,'2×2×2=8 possible sequences.'),('What is the chance of an even result from a fair die?',['1/2','1/6','2/3','1'],0,'Three of six results are even.'),('What changes with more trials?',['Experimental frequencies often stabilize','Theoretical fair-coin probability changes','The sample space disappears','Every trial becomes certain'],0,'More trials can reduce random fluctuations.'),('What is a sample space for one coin toss?',['Heads, tails','Heads only','Three heads','Heads and four'],0,'Both possible results belong in the sample space.')],
4:[('In P(A|B), the denominator is which probability?',['P(B)','P(A)','P(A∩B)','1−P(A)'],0,'Conditioning restricts the reference group to event B.'),('Does the percentage who passed among workshop attendees always equal the percentage of attendees among students who passed?',['No','Yes','Only if A is impossible','Yes for every survey'],0,'Reversing a conditional probability generally changes it.'),('If A and B are independent, P(A|B) equals what?',['P(A)','P(B)','P(A)+P(B)','Zero'],0,'Knowledge of B does not change the probability of A.'),('What is joint probability about?',['Both events together','Only event A','Only event B','Means of two variables'],0,'Joint probability describes the overlap.')],
5:[('For three fair tosses, what is P(exactly two heads)?',['3/8','1/8','1/2','2/3'],0,'There are three sequences with two heads among eight equally likely sequences.'),('Which is a binomial condition?',['Fixed independent trials','Unlimited interacting trials','Always continuous outcomes','Unknown number of attempts'],0,'Binomial models count successes in n independent trials with a fixed p.'),('Poisson is appropriate for what?',['Number of calls per hour','Exact waiting time','Final grades from 0 to 100','Student height'],0,'Poisson models counts in defined intervals.'),('If Poisson rate is 2 per hour, what is its expected count per hour?',['2','4','1/2','0'],0,'For Poisson, the mean count equals lambda.')],
6:[('What is z for x=80, mean=70 and SD=10?',['1','2','10','-1'],0,'(80−70)/10=1.'),('For a continuous model, P(X equals one exact number) is?',['0','1','0.5','Unknown but always > 0'],0,'Probability is measured by area over intervals.'),('What does the area under a full density curve equal?',['1','0','100','The mean'],0,'Total probability is one.'),('An exponential distribution commonly models what?',['Waiting time','Number of heads','Voter category','Age group labels'],0,'It can model waits between events at constant rate.')],
7:[('What happens to standard error as n increases?',['Usually decreases','Must increase','Stays fixed','Becomes the mean'],0,'SE of a mean scales approximately as 1/sqrt(n).'),('What is displayed in a sampling-distribution plot?',['Many sample statistics','Only one student','Only population values','Only residuals'],0,'Each plotted value is the statistic from another sample.'),('If population SD=10 and n=25, SE of mean is?',['2','10','5','0.4'],0,'10/sqrt(25)=2.'),('Does the central limit theorem require all raw data to be normal?',['No','Yes, always','Only when n=1','It concerns only medians'],0,'It describes sample means under suitable conditions.')],
9:[('A 95% confidence level refers to what?',['Long-run coverage of the procedure','A 95% chance for a fixed parameter after calculation','95% of raw observations','95% certainty that a hypothesis is true'],0,'In repeated samples about 95% of intervals from this method contain the true value.'),('Bootstrap sampling uses what?',['Replacement','No replacement ever','A new population','Only normally distributed data'],0,'The same original observation can appear more than once.'),('With unknown population SD, which interval often fits a mean?',['t-interval','Always z with 1.96','Only Poisson','Never an interval'],0,'The t interval accounts for estimating the SD from the sample.'),('What is a point estimate?',['A single estimated value','Any histogram','A p-value only','A causal conclusion'],0,'It is one number estimating a population parameter.')],
10:[('A p-value is calculated assuming which hypothesis?',['Null hypothesis','Alternative always true','Both false','Neither'],0,'The null and model assumptions define the reference distribution.'),('If p=0.03 and alpha=0.05, what is the decision?',['Reject the null','Prove the null','Accept the null as true','No inference possible'],0,'p<alpha gives evidence against the null.'),('A non-significant result proves the null hypothesis?',['No','Yes','If n is large','If t is positive'],0,'Failure to reject is not proof of equality.'),('df for a one-sample t-test with n=20 is?',['19','20','18','40'],0,'Degrees of freedom is n−1.')],
11:[('Before and after scores for the same students require what?',['Paired t-test','Independent t-test','Chi-square test only','Poisson'],0,'Each before score is matched with its after score.'),('Welch t-test is for which case?',['Independent means','Paired measurements only','Counts per hour','Categorical labels'],0,'Welch compares two independent means without assuming equal variances.'),('Paired t-test df for 12 pairs is?',['11','24','22','12'],0,'df=n−1 for n paired differences.'),('In a paired test, which values are analyzed?',['Within-person differences','Only all before values','Only group totals','Only ranks'],0,'Differences remove between-person baseline variation.')],
12:[('Can correlation alone establish causation?',['No','Yes','Only if r is positive','Only if r is above 0.5'],0,'Confounding or reverse causation may explain an association.'),('What does r close to -1 mean?',['Strong negative linear relationship','Strong positive relationship','No relationship','Proof of cause'],0,'Strong negative r means a decreasing linear pattern.'),('Which graph helps examine two numerical variables?',['Scatterplot','Pie chart only','Stacked bar only','Confusion matrix'],0,'A scatterplot shows paired numeric observations.'),('Can nonlinear association have Pearson r near zero?',['Yes','No','Only with 2 observations','Only with a p-value'],0,'Pearson r specifically measures linear association.')],
13:[('What is a residual?',['Observed minus fitted','Mean minus median','p-value minus alpha','Variance divided by n'],0,'Residual e=y−ŷ.'),('If slope is +3, a one-unit rise in x corresponds to?',['3 higher fitted units of y','3 fewer rows','Proven causation','3 higher units of x'],0,'Slope describes fitted change, holding other predictors fixed when applicable.'),('Does high R-squared prove causality?',['No','Yes','Only with a small dataset','Only for one predictor'],0,'Fit does not establish causal identification.'),('What graph checks residual patterns?',['Residuals versus fitted','Pie of p-values','Control limits only','Treemap'],0,'Residual-versus-fitted plot reveals systematic structure.')],
14:[('A significant ANOVA indicates what?',['At least one population mean differs','All pairs differ','Group means are equal','All data are normal'],0,'The F test only provides evidence not all means are equal.'),('What is in the numerator of the F statistic?',['Between-group mean square','Within-group mean square','Sample size','p-value'],0,'F=MS between/MS within.'),('What do control limits monitor?',['Process variation over time','Product specifications','Mean of a course','Correlation only'],0,'Control limits are statistical thresholds for stability.'),('Does a point outside a control limit imply a possible special cause?',['Yes','No','It proves product failure','It sets the new target'],0,'Out-of-limit points warrant investigating process changes.')]
}

# Add six plain-language term questions to make each instructional week a 10-question set.
import hashlib

def bank_for_week(week):
    if week in (8,15):
        topics=range(1,8) if week==8 else [9,10,11,12,13,14]
        pool=[]
        for k in topics: pool.extend(bank_for_week(k))
        # Stable variation without replacing authored questions.
        import random
        rng=random.Random(800+week)
        rng.shuffle(pool)
        return pool[:50]
    info=WEEKS[week]
    bank=[]
    for j,(prompt,opts,correct,explanation) in enumerate(SPECIAL[week]):
        bank.append(dict(id=f'{week}-S{j+1}',question=prompt,options=opts,correct=correct,explanation=explanation))
    own=info['terms'][:6]
    cross=[k for k in GLOSSARY if k not in own and k not in ('revision','review','interpretation')]
    import random
    for i,term in enumerate(own):
        distractors=random.Random(1000*week+i).sample(cross,3)
        answers=[term]+distractors
        random.Random(3000*week+i).shuffle(answers)
        bank.append(dict(id=f'{week}-T{i+1}',question=f'Which term means: {GLOSSARY[term]}',options=answers,correct=answers.index(term),explanation=f'{term.title()}: {GLOSSARY[term]}'))
    return bank
