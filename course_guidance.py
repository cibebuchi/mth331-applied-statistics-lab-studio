"""Short weekly motivations and conclusions for MATH 331.

Conclusions answer the three matching learning outcomes for each week.
"""

MOTIVATION = {1: {'reason': 'Before we use numbers to make decisions, we need to know what the data represent and which '
               'graphs show them clearly.',
     'use': 'Explore a new dataset and select a suitable graph.',
     'caution': 'A clear chart starts with understanding what each row and column records. Always label the axes and units.'},
 2: {'reason': 'Two classes can have the same average examination score but very different scores for '
               'individual students.',
     'use': 'Compare exam scores, salaries, prices or other numerical measurements.',
     'caution': 'An unusually high or low score can affect the average. Check the graph too.'},
 3: {'reason': 'Probability helps answer questions such as: How often might an event happen, and what '
               'changes when we know something else?',
     'use': 'Analyze surveys, chance experiments and events.',
     'caution': 'Actual results can differ from theoretical probabilities in a small experiment.'},
 4: {'reason': 'Knowing how many workshop attendees passed is not the same as knowing how many passing '
               'students attended. Bayes’ theorem helps answer the second question.',
     'use': 'Interpret exam results, survey responses or test outcomes when the question is reversed.',
     'caution': 'The two conditional probabilities can differ. Always check which group the question asks '
                'about.'},
 5: {'reason': 'Probability models answer different questions. Binomial counts successes in set attempts; '
               'Poisson counts events over time.',
     'use': 'Use binomial for a fixed number of yes/no trials; Poisson for counts such as calls per hour.',
     'caution': 'These models describe chances of outcomes. Estimating population parameters from samples is '
                'a different task.'},
 6: {'reason': 'Normal models describe bell-shaped measurements. Exponential models describe waits for the '
               'next arrival at a constant average rate.',
     'use': 'Use normal models for suitable measurements; exponential models for waiting until the next '
            'event at a steady average rate.',
     'caution': 'The exponential model is not suitable for arbitrary data. Check that the event-arrival '
                'assumptions fit.'},
 7: {'reason': 'If two people survey different samples, they may obtain different averages. We need to know '
               'how much sample averages can change.',
     'use': 'Understand why larger samples often give more reliable estimates of an average.',
     'caution': 'Standard deviation describes individual values. Standard error describes the variation of '
                'sample averages.'},
 8: {'reason': 'Review helps us choose the correct method rather than guess which formula to use.',
     'use': 'Prepare for the midterm using the methods from Weeks 1–7.',
     'caution': 'Start by identifying what the question asks and what data are available.'},
 9: {'reason': 'A sample average estimates a population mean. When the population standard deviation is '
               'unknown, a t-interval shows uncertainty using the sample standard deviation.',
     'use': 'Report an estimated average together with a margin of uncertainty.',
     'caution': 'A confidence interval depends on suitable sampling assumptions.'},
 10: {'reason': 'A business or school may claim an average value. A hypothesis test helps check whether '
                'sample results disagree with that claim.',
      'use': 'Test a stated target, such as a claimed average score or product weight.',
      'caution': 'A small p-value does not tell us the probability that the null hypothesis is true.'},
 11: {'reason': 'Sometimes we compare two separate groups. Other times we compare the same people before and '
                'after an activity.',
      'use': 'Compare two unrelated classes or before-and-after results from the same students.',
      'caution': 'Before-and-after measurements from the same students must stay paired.'},
 12: {'reason': 'Two measurements may increase or decrease together. A graph and correlation help describe '
                'their relationship.',
      'use': 'Explore whether two measurements, such as study time and scores, change together.',
      'caution': 'Correlation does not prove that one variable causes another to change.'},
 13: {'reason': 'Regression helps estimate a numerical result, such as daily sales, using information such '
                'as advertising or weather.',
      'use': 'Explain and predict outcomes such as sales, test scores or customer demand.',
      'caution': 'A model can fit current data well and still perform poorly on new data.'},
 14: {'reason': 'We may need to compare averages from three classes or check whether manufacturing '
                'measurements stay stable over time.',
      'use': 'Compare three or more groups and monitor repeated measurements over time.',
      'caution': 'A significant ANOVA does not tell us which specific groups differ; a control limit is not '
                 'a product specification.'},
 15: {'reason': 'The final review helps connect what we learned and choose the correct method for new '
                'questions.',
      'use': 'Prepare for the final examination and explain results with confidence.',
      'caution': 'Check your assumptions before making a conclusion.'}}

CONCLUSIONS = {1: ['Each row records one observation, such as one student, flower or bicycle trip. Each column records a variable describing that observation.',
     'Categories describe groups, such as majors. Numerical variables give quantities, such as exam scores.',
     'Use bar or pie charts to count categories, histograms to show numerical distributions, and boxplots or bars of group averages to compare numerical measurements across categories.'],
 2: ['The mean is the average, and the median is the middle value. The mode is the most common value. Range, '
     'variance and standard deviation measure how much values differ.',
     'Choose a numerical variable and compare its average and standard deviation. Make sure the measurements '
     'use the same units before comparing spreads.',
     'A boxplot or histogram shows the range and distribution of scores. Grouped graphs show whether the '
     'groups differ.'],
 3: ['Joint probability asks whether two things happen together. Conditional probability asks for a chance '
     'within a group we already know something about. A union means either event or both.',
     'For joint probability, divide by the overall total. For conditional probability, divide by the number '
     'in the stated group.',
     'Theoretical probability is what the model predicts. Experimental probability is what occurred in the '
     'simulation. More tosses often bring the two closer.'],
 4: ['The starting probability is the proportion of all students who attended. The likelihood is the '
     'proportion of attending students who passed.',
     'Among students who passed, count how many attended and divide by the total who passed. This answers '
     'the reversed question.',
     'Expected value is the average expected over many repetitions. Variance describes how much the possible '
     'results vary around it.'],
 5: ['Binomial answers questions such as “How many successes in 10 attempts?” It needs a fixed number of '
     'independent trials with the same chance of success.',
     'Poisson answers questions such as “How many calls arrive in one hour?” It models counts at a stable '
     'average event rate.',
     'The binomial horizontal axis counts successes in a fixed number of attempts. The Poisson horizontal '
     'axis counts events in a time interval. The vertical axis is probability in both.'],
 6: ['The mean is the center of a normal curve. The standard deviation shows its spread. A z-score tells us '
     'how many standard deviations a measurement is above or below the mean.',
     'An exponential model can estimate the wait until the next arrival, if arrivals happen independently at '
     'a steady average rate.',
     'The shaded area under either curve represents probability. Always read the horizontal axis and its '
     'units.'],
 7: ['One sample mean is one average. A sampling distribution shows averages calculated from many different '
     'samples of the same size.',
     'The theoretical standard error predicts the spread of sample means from a population. The simulated '
     'standard error measures their observed spread across repeated samples.',
     'Larger samples usually produce more stable averages. With suitable conditions, the distribution of '
     'sample means becomes approximately normal.'],
 8: ['Descriptive statistics describe data. Probability describes chance. Sampling tells us why estimated '
     'averages can change.',
     'First decide whether the question concerns a category, an event, a measurement or an average.',
     'Write the result with units, explain its meaning and mention one limitation.'],
 9: ['A population parameter is the unknown number we want to estimate. A sample statistic is calculated '
     'using observed data.',
     'When population variation is unknown, a t-based confidence interval uses the sample standard deviation '
     'and sample size, under suitable conditions.',
     'Both t-based and bootstrap intervals show uncertainty. The bootstrap uses repeated samples drawn with '
     'replacement from the observed data.'],
 10: ['The null hypothesis is the claim being tested. The alternative describes the difference we are '
      'looking for.',
      'The t-statistic compares the observed average with the claimed value using the estimated standard '
      'error. A z-test requires appropriate assumptions, such as known population standard deviation.',
      'The p-value tells us how unusual our result would be if the null hypothesis were true. Compare it '
      'with the significance level before concluding.'],
 11: ['Independent samples come from separate groups. Paired samples are two measurements from the same or '
      'matched people.',
      'Use a paired t-test for before-and-after scores. Use Welch’s t-test to compare two independent group '
      'means.',
      'A small p-value can show evidence of a difference, but also check whether the size of that difference '
      'matters.'],
 12: ['A scatterplot displays two numerical measurements for each observation.',
      'Correlation ranges from −1 to +1. Positive values mean an upward linear relationship; negative values '
      'mean a downward one.',
      'A relationship between variables does not automatically mean that one causes the other.'],
 13: ['The response is the result we want to explain or predict. A predictor is a variable used to help '
      'estimate it.',
      'The slope tells us how much the predicted result changes for a one-unit increase in a predictor, '
      'holding other included predictors constant.',
      'Residuals are actual minus predicted values. R-squared summarizes how closely the fitted model '
      'matches the observed data.'],
 14: ['ANOVA helps test whether the population averages of three or more groups are all equal.',
      'The F-statistic compares variation between groups with variation within groups. A small p-value '
      'suggests at least one group average differs.',
      'A control chart displays measurements over time with statistical boundaries. Points outside them '
      'should be investigated.'],
 15: ['Choose a method that matches the question and type of data.',
      'Explain results and figures using ordinary language and correct units.',
      'Before making a conclusion, check assumptions and limitations.']}


# V7 student-friendly explanations: aligned to the guided calculation workflow.
MOTIVATION[3].update(reason='Probability lets us reason about uncertainty. We know the possible outcomes of a random experiment, but cannot know which outcome will occur in any single trial.', use='Describe uncertain outcomes, compute their chances, and check long-run patterns in simulations.', caution='Random does not mean chaotic: possible outcomes and long-run probabilities can be described even when the next outcome is uncertain.')
MOTIVATION[4].update(reason='We often start with a belief about how likely something is. Bayes’ theorem shows how new evidence can change that belief.', use='Update a starting probability when evidence arrives: an alert, a forecast, a survey result, or another observation.', caution='Identify P(A), P(B | A) and P(B) carefully. Conditional probabilities reverse the question when the given event changes.')
MOTIVATION[5].update(reason='A distribution helps us describe how likely different event counts are. Binomial counts successes in a fixed set of yes/no attempts; Poisson counts events during a defined period or region.', use='For example, count quiz questions answered correctly or the number of calls arriving per hour.', caution='Choose the model from how events arise. These probability models describe outcomes; estimating population parameters is a separate task.')
MOTIVATION[6].update(reason='Normal (Gaussian) distributions describe suitable measurements near a typical value; exponential distributions describe waits for the next arrival at a constant average rate.', use='A normal distribution may describe roughly symmetric bell-shaped measurements; an exponential distribution may describe waiting time when arrivals are independent at a constant average rate.', caution='The exponential distribution does not fit arbitrary waiting-time data. Check arrival assumptions; a normal model also needs a suitable measurement shape.')
MOTIVATION[7].update(reason='Different random samples can have different averages. The central limit theorem helps explain why the distribution of sample averages becomes more predictable as sample size increases.', use='Examine how sample size affects the variability and distribution of survey averages or measurement averages.', caution='Sample standard deviation describes individual observations; standard error describes the variability of sample means.')
MOTIVATION[9]['caution']='The reliability of a confidence interval depends on sampling, independence and distribution conditions. Use t when the population standard deviation is unknown and conditions support it; z applies in appropriate known-standard-deviation settings.'
CONCLUSIONS[4]=['P(A) is the starting probability before we learn B. P(B | A) describes how often the evidence appears when A is true.','Use P(A | B) = P(B | A) × P(A) ÷ P(B) to find the probability of A after observing B.','Compare P(A) with P(A | B) in everyday words. New evidence can increase or decrease the probability; it does not prove A.']
CONCLUSIONS[5]=['Binomial counts successes from a fixed number n of independent attempts with the same success probability p.','Poisson counts events during a defined interval when an approximately constant average event rate λ is suitable.','To choose, ask whether the question fixes a number of attempts (binomial) or describes event arrivals per interval (Poisson). State what k means, choose the formula, and interpret the probability.']
CONCLUSIONS[12]=['A scatterplot reveals pattern, direction and unusual values between two numerical variables. A line of best fit summarizes a linear trend.','Pearson measures linear association, while Spearman and Kendall use ordering information and can reveal monotonic relationships.','No association statistic or fitted line, by itself, proves that one variable causes another.']
CONCLUSIONS[13]=['The response is what we want to predict; the predictor variables are inputs to a simple or multiple linear model.','A simple regression has one predictor; multiple regression includes several and can estimate associations holding other predictors constant.','R² measures fitted explanatory power, while MAE and RMSE summarize prediction errors; check out-of-sample results to assess generalization.']

def validate(learning_outcomes):
    expected = set(range(1, 16))
    if set(MOTIVATION) != expected or set(CONCLUSIONS) != expected:
        raise ValueError('Every week needs motivation and conclusions.')
    for week in expected:
        if len(CONCLUSIONS[week]) != len(learning_outcomes[week]):
            raise ValueError(f'Week {week}: learning outcomes and conclusions do not match.')
        for part in ('reason', 'use', 'caution'):
            if not MOTIVATION[week][part].strip():
                raise ValueError(f'Week {week}: missing {part}.')
