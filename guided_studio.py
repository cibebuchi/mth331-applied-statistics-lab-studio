"""Incremental, student-led calculations for MTH 331; no external services."""
import io
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
import streamlit as st
from pathlib import Path
from visual_studio import nice, shown_df, value_label, IDENTIFIERS, BINARY_NUMERIC

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'

DATASET_TITLES = {
 'student_demo.csv': 'Student scores and study habits — Practice data',
 'student_assignment.csv': 'Student scores and study habits — Group data',
 'iris_real.csv': 'Iris flower measurements',
 'wine_real.csv': 'Wine measurements',
 'diabetes_real.csv': 'Medical research measurements',
 'bike_demo.csv': 'Bicycle trips and weather — Practice data',
 'bike_assignment.csv': 'Bicycle trips and weather — Group data',
 'paired_demo.csv': 'Before-and-after scores — Practice data',
 'paired_assignment.csv': 'Before-and-after scores — Group data',
 'factory_demo.csv': 'Factory measurements — Practice data',
 'factory_assignment.csv': 'Factory measurements — Group data',
 'purchase_demo.csv': 'Customer purchases — Practice data',
 'purchase_assignment.csv': 'Customer purchases — Group data',
}


PROMPTS={
 1:['Inspect the dataset: observations, columns, types and missing values.', 'Summarize one numerical variable: mean, median and range.', 'Visualize categories using a bar chart or pie chart.', 'Visualize a numerical variable using a histogram or boxplot.', 'Compare a numerical variable across categories with a boxplot or bar chart.'],
 2:['Compute the mean and see its formula.', 'Find median, mode, and range.', 'Calculate sample variance and sample standard deviation.', 'Compare groups visually.'],
 3:['Identify the theoretical probability for a fair coin or six-sided die.', 'Run 5 random trials.', 'Run 100 random trials.', 'Run 500 random trials.', 'Run 1,000 random trials.', 'Run 2,000 random trials and compare the observed rate.'],
 4:['Identify event A and its starting probability P(A).', 'Identify the new evidence B and P(B | A).', 'Identify the overall probability P(B).', 'Multiply P(B | A) by P(A).', 'Calculate P(A | B) with Bayes’ theorem.', 'Explain how the probability changed after observing B.'],
 5:['Specify the binomial number of trials and probability of success.', 'Compute an exact binomial probability.', 'Compute the chance of at least a target number of successes.', 'Specify an average event rate for the Poisson model.', 'Calculate the chance of exactly k events.', 'Compare binomial and Poisson: when to use each, its parameters and formula.'],
 6:['Choose a typical measurement and its normal-distribution mean and standard deviation.', 'Find the z-score for a chosen measurement.', 'Compute the normal probability below the measurement.', 'Set an average arrival rate for the exponential distribution.', 'Compute the probability of waiting longer than the chosen time.', 'Compare what the two distributions describe.'],
 7:['Select a sample size and understand the population.', 'Draw repeated samples and inspect the means.', 'Compute the empirical standard error.', 'Compare with the theoretical standard error.', 'Increase sample size to see the central limit theorem.'],
 9:['Inspect the sample size and mean.', 'Calculate sample standard deviation and standard error.', 'Find the t critical value.', 'Calculate a confidence interval.', 'Interpret its meaning and check the sampling assumptions.'],
 10:['State the population-mean claim and alternative; choose t or z.', 'Calculate sample mean and appropriate standard error.', 'Calculate the appropriate t or z statistic.', 'Compute the two-sided p-value.', 'Make and explain the decision at the chosen significance level.'],
 11:['Decide whether groups are paired or independent.', 'Compute the two sample means and their difference.', 'Run the appropriate paired or Welch t-test.', 'Interpret the p-value and limitations.'],
 12:['Select the two quantitative variables and preview the scatterplot.', 'Compute Pearson correlation.', 'Compute Spearman rank correlation.', 'Compute Kendall rank correlation.', 'Add a least-squares line of best fit and compare associations.'],
 13:['Choose one response and one explanatory variable.', 'Fit a simple linear regression model.', 'Inspect R², MAE, and RMSE.', 'Fit a multiple regression model when more predictors exist.', 'Compare fit and discuss the possibility of overfitting.'],
 14:['Select a numerical response and a category with at least three groups.', 'Compare the group counts and averages.', 'Compute one-way ANOVA F and p-value.', 'Visualize group means and interpret limitations.']
}

EXAMPLES={
 4:[('Email spam: An email contains “discount”. What is the chance it is spam?',.20,.60,.30),
    ('Study session: A student passed. What is the chance they attended?',.30,.70,.40),
    ('Product inspection: An item was flagged. What is the chance it is defective?',.10,.80,.20),
    ('Rain alert: An alert appeared. What is the chance of rain?',.25,.80,.40),
    ('Campus library: A student studies on Sunday. What is the chance they use the library weekly?',.40,.60,.50),
    ('Bus warning: A warning appeared. What is the chance the bus is delayed?',.15,.80,.30)],
 5:['Free throws made out of 10 attempts','Correct quiz answers out of 8','Purchases among 12 visitors',
    'Calls received in one hour','Students arriving in a 10-minute break','Bike rentals in 30 minutes'],
 6:['Exam scores','Package weights','Manufacturing measurements',
    'Time until the next customer','Time until the next message','Time until the next bus (if independent arrivals at a steady rate)'],
}
BINOMIAL_CASES=[(10,.70,7),(8,.75,6),(12,.30,5)]
POISSON_CASES=[(3.,2),(5.,4),(2.,3)]
NORMAL_CASES=[(75.,10.,85.),(500.,25.,525.),(20.,2.,23.)]
EXP_CASES=[(.25,4.),(.50,3.),(.10,8.)]
GROUP_TASK_STEPS={
 5:{'binomial':['Identify the number of trials n, success chance p, and target k.',
               'Calculate exactly k successes and explain the formula.',
               'Calculate at least k successes and interpret the binomial graph.'],
    'poisson':['Identify the time interval, the average count λ, and target count k.',
               'Calculate exactly k events and explain the formula.',
               'Calculate at most k events, plot the probabilities, and interpret.']},
 6:{'normal':['Describe the measured quantity, mean μ and standard deviation σ.',
              'Calculate the z-score for your selected observation.',
              'Calculate a normal probability and interpret the shaded proportion.'],
    'exponential':['Explain the question about waiting until the next event.',
                   'Identify the event arrival rate λ and mean waiting time.',
                   'Calculate a waiting-time probability and interpret the graph.']}
}


def evidence_key(week,part,dataset,variable,step,options=None):
    """Stable distinct ID for one task/variable/step, without personal identifiers."""
    details=json.dumps([week,part,dataset,variable,step,options or {}],sort_keys=True,default=str)
    return hashlib.sha256(details.encode('utf-8')).hexdigest()[:16]


def _chart(fig,week,key,evidence_id=None):
    st.pyplot(fig,use_container_width=True)
    b=io.BytesIO();fig.savefig(b,format='png',dpi=160,bbox_inches='tight');plt.close(fig)
    st.download_button('Download figure for Friday slides',b.getvalue(),f'MTH331_Week{week}_{key}.png','image/png',key=f'plotdownload_{week}_{key}')
    st.session_state[f'guided_chart_{week}']=b.getvalue()
    if evidence_id is not None:
        st.session_state.setdefault(f'group_figures_{week}',{})[evidence_id]=b.getvalue()

# Only student-selected inputs may affect a revealed result. The earlier app
# accidentally included its own reveal flag in the fingerprint, so clicking
# Calculate and explain immediately hid the answer again on rerun.
_INPUT_PREFIXES = (
    'gcol_', 'gcategory_', 'plottype_', 'numplot_', 'exp_', 'bayescase_',
    'prior_', 'like_', 'fpr_', 'case_', 'n_', 'p_', 'k_', 'lam_', 'mu_',
    'sd_', 'value_', 'rate_', 't_', 'samplesize_', 'reps_', 'conf_',
    'claim_', 'method_', 'alpha_', 'sigma_', 'paired_', 'groups_',
    'other_', 'pred_', 'others_', 'category_', 'gdata_',
)


def student_input_values(state, key):
    """Collect only this exercise's actual selections, never navigation state."""
    return {
        k: str(v) for k, v in state.items()
        if k.startswith(_INPUT_PREFIXES) and (k.endswith('_' + key) or ('_' + key + '_') in k)
    }



def _valid_single_choice(widget_key, options):
    """Clear a no-longer-valid secondary selection without changing the lab step.

    For instance, a regression response might become the previously chosen
    predictor. Streamlit must then choose a new valid predictor, not accidentally
    regress a variable against itself or crash on duplicate columns.
    """
    saved=st.session_state.get(widget_key)
    if saved is not None and saved not in options:
        st.session_state.pop(widget_key,None)


def _valid_multiple_choices(widget_key, options):
    """Keep the valid predictor choices when the response variable changes."""
    saved=st.session_state.get(widget_key)
    if saved is not None:
        clean=[choice for choice in saved if choice in options]
        if clean!=list(saved):
            st.session_state[widget_key]=clean


def result_fingerprint(week, mode, assigned_part, dataset, variable, step, state):
    """Identical result before and after a Streamlit button-triggered rerun."""
    return evidence_key(week, assigned_part, dataset, variable, step, student_input_values(state, f'{week}_{mode}'))


def _source_identity(selected, upload):
    if upload is None:
        return 'builtin:' + selected
    return 'upload:' + hashlib.sha256(upload.getvalue()).hexdigest()


def _read_source(selected, upload):
    if upload is not None:
        return pd.read_csv(io.BytesIO(upload.getvalue()))
    return pd.read_csv(DATA / selected)


def _dataset(week,key):
    """Require an explicit dataset confirmation and preview before calculations.

    Switching selections never silently analyzes stale data: the user must
    confirm the new dataset, see the actual rows, and then start the lab.
    """
    files={1:'student_demo.csv',2:'student_demo.csv',7:'student_demo.csv',9:'student_demo.csv',10:'student_demo.csv',11:'paired_demo.csv',12:'iris_real.csv',13:'student_demo.csv',14:'student_demo.csv'}
    available=['student_demo.csv','student_assignment.csv','iris_real.csv','wine_real.csv','diabetes_real.csv','bike_demo.csv','bike_assignment.csv','paired_demo.csv','paired_assignment.csv','factory_demo.csv','factory_assignment.csv','purchase_demo.csv','purchase_assignment.csv']
    default='student_assignment.csv' if key=='group' and week in (1,2,7,9,10,13,14) else files.get(week,'student_demo.csv')
    if key=='group' and week==12:default='wine_real.csv'
    st.markdown('#### Select a dataset')
    selected=st.selectbox('Choose a dataset', available, index=available.index(default),
                          format_func=lambda file: DATASET_TITLES.get(file, nice(file)),key=f'gdata_{week}_{key}')
    upload=st.file_uploader('Or upload your own CSV (optional)',type='csv',key=f'gupload_{week}_{key}')
    identity=_source_identity(selected, upload)
    committed_key=f'guided_data_commit_{week}_{key}'
    started_key=f'guided_data_started_{week}_{key}'
    description='Uploaded dataset' if upload is not None else DATASET_TITLES.get(selected,nice(selected))
    committed=st.session_state.get(committed_key)
    if not isinstance(committed,dict) or committed.get('identity') != identity:
        st.write('Click **Use this dataset** to see the observations and variables before doing any calculations.')
        if st.button('Use this dataset',type='primary',key=f'guided_use_data_{week}_{key}'):
            try:
                df=_read_source(selected,upload)
                if df.empty:raise ValueError('The dataset has no observations.')
                numeric=[c for c in df.select_dtypes(include='number').columns
                         if c not in IDENTIFIERS | BINARY_NUMERIC and c.lower() not in ('id','index')
                         and not c.lower().endswith(('_id',' id')) and df[c].notna().sum()>=3]
                if not numeric:raise ValueError('The dataset needs at least one numerical variable with three observed values.')
            except Exception as exc:
                st.error(f'Unable to use this dataset: {exc}')
                return None
            st.session_state[committed_key]={'identity':identity,'data':df,'numeric':numeric,'description':description}
            st.session_state.pop(started_key,None)
            st.session_state[f'guided_step_{week}_{key}']=0
            st.session_state.pop(f'guided_reveal_{week}_{key}',None)
            st.session_state.pop(f'guided_signature_{week}_{key}',None)
            if key=='class':st.session_state[f'guided_done_{week}_class']=False
            st.rerun()
        return None
    df=committed['data']
    numeric=committed['numeric']
    st.success(f'Using: {committed["description"]}')
    started=st.session_state.get(started_key)==identity
    with st.expander('View the selected dataset',expanded=not started):
        st.write(f'**{len(df):,} observations (rows)** and **{len(df.columns)} variables (columns)**.')
        st.write('Each row describes one observation. Each column contains a measurement or a category.')
        st.dataframe(shown_df(df.head(25)),hide_index=True,use_container_width=True)
        if len(df)>25:st.caption(f'Displaying the first 25 of {len(df):,} observations. Download the dataset to see every row.')
        definitions=[]
        for col in df.columns:
            if col in numeric:kind='Numerical measurement'
            elif col in IDENTIFIERS:kind='Identifier'
            elif col in BINARY_NUMERIC or not pd.api.types.is_numeric_dtype(df[col]):kind='Category'
            else:kind='Numerical / coded variable'
            definitions.append({'Variable':nice(col),'Type':kind,'Missing values':int(df[col].isna().sum())})
        st.markdown('**About the variables**')
        st.dataframe(pd.DataFrame(definitions),hide_index=True,use_container_width=True)
        st.download_button('Download the selected dataset (CSV)',df.to_csv(index=False).encode('utf-8'),
                           file_name=f'MTH331_Week{week}_Selected_Data.csv',mime='text/csv',
                           key=f'guided_dataset_download_{week}_{key}')
    if not started:
        if st.button('Start guided calculations →',type='primary',key=f'guided_start_data_{week}_{key}'):
            st.session_state[started_key]=identity
            st.session_state[f'guided_step_{week}_{key}']=0
            st.session_state.pop(f'guided_reveal_{week}_{key}',None)
            st.rerun()
        return None
    return df,numeric,committed['description']


def guided_lab(week,mode='class',assigned_part=None,scenario_index=None):
    """Show one question at a time; never reveal its calculation until requested."""
    if week not in PROMPTS:return st.info('Review week: use Wrap-Up and Exam Practice.')
    key=f'{week}_{mode}'; stepkey=f'guided_step_{key}'; signature_key=f'guided_signature_{key}'
    df=cols=dataset=None
    if week in (1,2,7,9,10,11,12,13,14):
        chosen=_dataset(week,mode)
        if chosen is None:
            return
        df,cols,dataset=chosen
        preferred='exam_score' if 'exam_score' in cols else ('after_score' if week==11 and 'after_score' in cols else cols[0])
        xname=st.selectbox('Choose a numerical variable',cols,index=cols.index(preferred),format_func=nice,key=f'gcol_{key}')
        x=df[xname].dropna().to_numpy(dtype=float)
        if len(x)<3:st.warning('Select a variable with at least three observations.');return
    else:xname='';x=np.array([])
    # A variable, chart, scenario, confidence level, or other exercise input
    # may change the result for THIS step, but must never move the student to
    # an earlier step. Only an explicitly confirmed different dataset (handled
    # in _dataset) or a different GROUP assignment is a new activity.
    # The confirmed identity distinguishes uploads even if they share a title.
    source=st.session_state.get(f'guided_data_commit_{week}_{mode}', {})
    dataset_identity=source.get('identity') if df is not None else 'no-dataset'
    context=(dataset_identity,assigned_part,scenario_index)
    if st.session_state.get(signature_key)!=context:
        st.session_state[signature_key]=context
        st.session_state[stepkey]=0
        if mode=='class':st.session_state[f'guided_done_{week}_class']=False
    step=st.session_state.setdefault(stepkey,0);tasks=PROMPTS[week]
    if mode=='group' and week in GROUP_TASK_STEPS and scenario_index is not None:
        model=('binomial' if scenario_index<3 else 'poisson') if week==5 else ('normal' if scenario_index<3 else 'exponential')
        tasks=GROUP_TASK_STEPS[week][model]
    # In the Friday group studio, a group member works only on their chosen
    # Week 1 question, not the entire Wednesday sequence five times.
    week1_part_steps={
        'A': [2],  # categorical frequencies and a bar/pie chart
        'B': [1,3],  # numerical summary followed by histogram/boxplot
        'C': [4],  # numerical measurements across categories
        'D': [0],  # observations, variables and missing data
    }
    if week==1 and mode=='group' and assigned_part:
        letter=assigned_part.strip().split(' ',1)[0]
        question_steps=week1_part_steps.get(letter)
        if question_steps:
            tasks=[PROMPTS[1][i] for i in question_steps]
    step=min(step,len(tasks)-1)
    activity_step=(question_steps[step] if week==1 and mode=='group' and assigned_part
                   and question_steps else step)
    st.progress((step+1)/len(tasks));st.caption(f'Step {step+1} of {len(tasks)}')
    st.markdown(f'#### {tasks[step]}')
    results=[];fig=None;formula='';meaning='';decision_text='';comparison=None;plotkey=f'{mode}_{step}'
    def add(k,v):
        if np.isscalar(v):results.append((k,round(float(v),6) if isinstance(v,(float,np.floating)) else v))
    if week in (1,2):
        if activity_step==0:
            if week==1:
                add('Observations / rows',len(df));add('Variables / columns',len(df.columns));add('Missing values',int(df.isna().sum().sum()));st.caption('Calculate to see the first seven observations.')
                meaning='Each row is one observation. Columns record measured quantities or categories. Check whether there are missing values before drawing conclusions.'
            else:
                add('Mean',np.mean(x));formula=r'\bar{x}=\frac{\sum_{i=1}^{n} x_i}{n}';meaning='Add the observed values and divide by the number of observations. The mean describes the center but is sensitive to extreme values.'
        elif (week==1 and activity_step==1) or (week==2 and step==1):
            add('Mean',np.mean(x));add('Median',np.median(x));add('Mode',pd.Series(x).mode().iloc[0]);add('Range',np.ptp(x));formula=r'\bar{x}=\frac{\sum x_i}{n},\quad \mathrm{Range}=x_{\max}-x_{\min}'
            meaning='Compare the mean and median. A large difference may signal skew or unusual observations.'
        elif week==2 and step==2:
            add('Sample variance',np.var(x,ddof=1));add('Sample standard deviation',np.std(x,ddof=1));formula=r's^2=\frac{\sum (x_i-\bar{x})^2}{n-1},\quad s=\sqrt{s^2}'
            meaning='Variance averages squared distances from the sample mean (using n−1). Standard deviation is in the original units.'
        else:
            # Week 1: introduce only one-variable displays and comparisons of a
            # numerical variable by category. Scatterplots belong in Week 12.
            category_plot=(week==1 and activity_step in (2,4)) or week==2
            cat=[c for c in df.columns if c!=xname and c not in IDENTIFIERS
                 and 2<=df[c].nunique(dropna=True)<=12]
            if category_plot and cat:
                _valid_single_choice(f'gcategory_{key}',cat)
                group=st.selectbox('Choose a category to compare',cat,format_func=nice,key=f'gcategory_{key}')
                if week==1 and activity_step==2:
                    choices=['Bar chart','Pie chart']
                    plot_type=st.radio('Chart type',choices,horizontal=True,key=f'plottype_{key}')
                    fig,ax=plt.subplots()
                    counts=df[group].value_counts(dropna=False)
                    if plot_type=='Pie chart':
                        ax.pie(counts.values,labels=[value_label(v) for v in counts.index],autopct='%1.0f%%')
                    else:
                        ax.bar([value_label(v) for v in counts.index],counts.values)
                        ax.set(xlabel=nice(group),ylabel='Number of observations')
                    add('Categories shown',len(counts))
                    meaning='A bar or pie chart counts how many observations belong to each category. Which category has the most and the fewest observations?'
                else:
                    plot_type=st.radio('Compare the groups using',['Boxplot by category','Bar chart of group averages'],horizontal=True,key=f'plottype_{key}_group')
                    complete=df[[group,xname]].dropna()
                    if complete.empty:
                        return st.warning('No observations are available for this variable and category combination.')
                    fig,ax=plt.subplots()
                    if plot_type=='Boxplot by category':
                        labels=[value_label(v) for v in complete[group].drop_duplicates().tolist()]
                        categories=complete[group].drop_duplicates().tolist()
                        arrays=[complete.loc[complete[group]==v,xname].to_numpy() for v in categories]
                        ax.boxplot(arrays,tick_labels=labels)
                        ax.set(xlabel=nice(group),ylabel=nice(xname))
                        meaning='Each box summarizes the middle half of a group. Compare the typical values and spreads across categories, and look for unusual observations.'
                    else:
                        averages=complete.groupby(group,observed=True)[xname].mean()
                        ax.bar([value_label(v) for v in averages.index],averages.values)
                        ax.set(xlabel=nice(group),ylabel=f'Average {nice(xname)}')
                        meaning='Each bar represents the average numerical value for one category, not the number of observations. Compare the heights and explain what the group differences mean.'
                    add('Categories compared',complete[group].nunique())
                    st.caption('The selected numerical variable is compared across the categories you chose.')
            elif category_plot and not cat:
                st.warning('This dataset does not have a suitable category for this comparison. Choose another dataset or upload one with categorical groups.')
                return
            else:
                plot_type=st.radio('Numerical chart',['Histogram','Boxplot'],horizontal=True,key=f'numplot_{key}')
                fig,ax=plt.subplots()
                if plot_type=='Histogram':ax.hist(x,bins='auto',edgecolor='white');ax.set(xlabel=nice(xname),ylabel='Frequency')
                else:ax.boxplot(x);ax.set(ylabel=nice(xname))
                meaning='Describe the numerical distribution shape, center, and spread; check for unusual observations.'
    elif week==3:
        experiments=['Fair coin: heads','Fair die: even','Fair die: greater than 4']
        if mode=='group' and scenario_index is not None:
            experiment=experiments[scenario_index % len(experiments)];st.write('**Your assigned random event:** '+experiment)
        else:experiment=st.radio('Chance experiment',experiments,horizontal=True,key=f'exp_{key}')
        theoretical=1/3 if experiment.endswith('greater than 4') else .5
        add('Theoretical probability',theoretical);formula=r'P(A)=\frac{\text{favorable equally likely outcomes}}{\text{all equally likely outcomes}}'
        if step:
            counts=[0,5,100,500,1000,2000];n=counts[step];rng=np.random.default_rng(331+week)
            draws=rng.integers(1,7,size=n) if experiment.startswith('Fair die') else rng.integers(0,2,size=n)
            trials=draws if experiment.startswith('Fair coin') else ((draws>4) if experiment.endswith('greater than 4') else (draws%2==0)).astype(int)
            observed=np.cumsum(trials)/np.arange(1,n+1);add('Trials',n);add('Experimental probability',observed[-1]);add('Absolute difference',abs(observed[-1]-theoretical))
            fig,ax=plt.subplots();ax.plot(np.arange(1,n+1),observed,label='Experimental rate');ax.axhline(theoretical,linestyle='--',label='Theoretical');ax.set(xlabel='Trials completed',ylabel='Probability',ylim=(0,1));ax.legend()
        meaning='We know every possible outcome but cannot predict an individual random result. Over many repeated trials, the experimental frequency often approaches the theoretical probability.'
    elif week==4:
        labels=EXAMPLES[4]
        if mode=='group' and scenario_index is not None:
            choice=scenario_index%len(labels)
            st.write('**Question:** '+labels[choice][0])
        else:
            choice=st.selectbox('Choose an everyday Bayes question',range(len(labels)),
                                format_func=lambda i:labels[i][0],key=f'bayescase_{key}')
        _,a0,ba0,b0=labels[choice]
        casekey=f'{key}_case{choice}'
        from group_probability import BAYES_QUESTIONS
        st.write('**Event A:** '+BAYES_QUESTIONS[choice]['a'])
        st.write('**Evidence B:** '+BAYES_QUESTIONS[choice]['b'])
        st.write('**Research question:** '+BAYES_QUESTIONS[choice]['question'])
        a=st.number_input('P(A): starting probability',0.0,1.0,float(a0),.01,key=f'prior_{casekey}')
        ba=st.number_input('P(B | A): chance of the evidence if A occurs',0.0,1.0,float(ba0),.01,key=f'like_{casekey}')
        b=st.number_input('P(B): overall chance of the evidence',0.001,1.0,float(b0),.01,key=f'fpr_{casekey}')
        if b < ba*a-1e-9 or b > ba*a+(1-a)+1e-9:
            st.warning('The three probabilities cannot describe one situation. Check P(A), P(B | A) and P(B).')
            return
        joint=ba*a;after=joint/b
        if step==0:add('Starting probability P(A)',a)
        elif step==1:add('P(B | A)',ba)
        elif step==2:add('Overall P(B)',b)
        elif step==3:
            add('P(B | A) × P(A)',joint)
            formula=r'P(A\cap B)=P(B\mid A)P(A)'
        elif step==4:
            add('Updated probability P(A | B)',after)
            formula=r'P(A\mid B)=\frac{P(B\mid A)P(A)}{P(B)}'
        else:
            add('Starting probability',a)
            add('Updated probability',after)
            add('Change (percentage points)',100*(after-a))
            formula=r'P(A\mid B)=\frac{P(B\mid A)P(A)}{P(B)}'
        if step<3:
            meaning='Read each given probability carefully. P(A) is before observing B; P(B | A) and P(B) are used to calculate the update.'
        elif step==3:
            meaning=f'Multiply {ba:.2f} by {a:.2f}: the joint probability of A and B is {joint:.3f}.'
        else:
            meaning=(f'Using ({ba:.2f} × {a:.2f}) ÷ {b:.2f}, the updated probability is {after:.1%}. '
                     f'It started at {a:.1%}; evidence B changed it to {after:.1%}. '
                     'This is a probability, not a guarantee.')
    elif week==5:
        # Final step is a teaching comparison, not another Poisson graph.
        if step==5 and mode=='class':
            comparison=pd.DataFrame([
                {'Question':'What does it count?', 'Binomial':'Successes in a FIXED number of yes/no attempts',
                 'Poisson':'Events occurring during a stated time or space interval'},
                {'Question':'Information to identify', 'Binomial':'n (attempts), p (chance of success), k (target count)',
                 'Poisson':'λ (average events per interval), k (target count)'},
                {'Question':'Is the number of attempts fixed?', 'Binomial':'Yes', 'Poisson':'No'},
                {'Question':'Example', 'Binomial':'Exactly 7 successful free throws out of 10',
                 'Poisson':'Exactly 2 phone calls in one hour'},
                {'Question':'When appropriate', 'Binomial':'Independent attempts with the same success probability',
                 'Poisson':'Independent arrivals at an approximately steady average rate'}])
            meaning=('Binomial answers “How many successes in a set number of trials?” '
                     'Poisson answers “How many events happen in a given interval?” '
                     'Choose based on the question and its assumptions—not the shape of a graph.')
            formula=r'\begin{aligned}\mathrm{Binomial:}\quad P(X=k)&=\binom{n}{k}p^k(1-p)^{n-k}\\\mathrm{Poisson:}\quad P(X=k)&=\frac{e^{-\lambda}\lambda^k}{k!}\end{aligned}'
        else:
            if mode=='group' and scenario_index is not None:
                choice=scenario_index%6;st.write('**Assigned everyday question:** '+EXAMPLES[5][choice])
            else:
                options=range(3) if step<3 else range(3,6)
                choice=st.selectbox('Everyday question',options,format_func=lambda i:EXAMPLES[5][i],
                                    key=f'case_{key}_{"binom" if step<3 else "poisson"}')
            casekey=f'{key}_case{choice}'
            binom=choice<3
            if binom:
                n0,p0,k0=BINOMIAL_CASES[choice]
                n=st.number_input('Number of independent attempts n',1,100,n0,key=f'n_{casekey}')
                p=st.number_input('Chance of success on one attempt p',0.,1.,p0,.05,key=f'p_{casekey}')
                k=st.number_input('Target number of successes k',0,int(n),min(k0,int(n)),key=f'k_{casekey}')
                if mode=='group' and scenario_index is not None:
                    if step==0:add('Number of attempts n',n);add('Success probability p',p);add('Target k',k)
                    elif step==1:add('P(X = k)',stats.binom.pmf(k,n,p));formula=r'P(X=k)=\binom nk p^k(1-p)^{n-k}'
                    else:add('P(X ≥ k)',stats.binom.sf(k-1,n,p));formula=r'P(X\ge k)=1-P(X\le k-1)'
                else:
                    if step==0:add('n',n);add('p',p)
                    elif step==1:add('P(X = k), binomial',stats.binom.pmf(k,n,p));formula=r'P(X=k)=\binom nk p^k(1-p)^{n-k}'
                    elif step==2:add('P(X ≥ k), binomial',stats.binom.sf(k-1,n,p));formula=r'P(X\ge k)=1-P(X\le k-1)'
                if step==2:
                    xx=np.arange(n+1);fig,ax=plt.subplots();ax.bar(xx,stats.binom.pmf(xx,n,p));ax.set(xlabel='Number of successes',ylabel='Probability')
                meaning=('Binomial counts successes from a fixed number n of independent yes/no attempts. '
                         'The chance of success p should be constant. State whether the problem says exactly k, at least k or at most k.')
            else:
                lam0,k0=POISSON_CASES[choice-3]
                lam=st.number_input('Average event count λ during the chosen interval',.01,100.,lam0,.5,key=f'lam_{casekey}')
                k=st.number_input('Target count k',0,100,k0,key=f'k_{casekey}')
                if mode=='group' and scenario_index is not None:
                    if step==0:add('Average count λ',lam);add('Target k',k)
                    elif step==1:add('P(X = k)',stats.poisson.pmf(k,lam));formula=r'P(X=k)=\frac{e^{-\lambda}\lambda^k}{k!}'
                    else:add('P(X ≤ k)',stats.poisson.cdf(k,lam));formula=r'P(X\le k)=\sum_{j=0}^k P(X=j)'
                else:
                    if step==3:add('Average events λ',lam)
                    elif step==4:add('P(X = k), Poisson',stats.poisson.pmf(k,lam));formula=r'P(X=k)=\frac{e^{-\lambda}\lambda^k}{k!}'
                if (scenario_index is not None and mode=='group' and step>=2) or (scenario_index is None and step==4):
                    xx=np.arange(0,max(10,int(lam+4*np.sqrt(lam))));fig,ax=plt.subplots();ax.bar(xx,stats.poisson.pmf(xx,lam));ax.set(xlabel='Number of events',ylabel='Probability')
                meaning=('Poisson counts events within a particular time or space interval. '
                         'Identify λ for that same interval and state the target count k. '
                         'A roughly constant arrival rate and independent events are important assumptions.')
    elif week==6:
        if mode=='group' and scenario_index is not None:
            choice=scenario_index%6;st.write('**Assigned everyday question:** '+EXAMPLES[6][choice])
        else:
            options=range(3) if step<3 else range(3,6)
            choice=st.selectbox('Everyday question',options,format_func=lambda i:EXAMPLES[6][i],key=f'case_{key}_{"normal" if step<3 else "exponential"}')
        casekey=f'{key}_case{choice}'
        if choice<3:
            mu0,sd0,v0=NORMAL_CASES[choice]
            mu=st.number_input('Typical measurement / normal mean μ',value=mu0,key=f'mu_{casekey}')
            sd=st.number_input('Population standard deviation σ',min_value=.01,value=sd0,key=f'sd_{casekey}')
            v=st.number_input('Observed threshold x',value=v0,key=f'value_{casekey}')
            if mode=='group' and scenario_index is not None:
                if step==0:add('Mean μ',mu);add('Standard deviation σ',sd)
                elif step==1:add('z-score',(v-mu)/sd);formula=r'z=\frac{x-\mu}{\sigma}'
                else:add('P(X ≤ x)',stats.norm.cdf(v,mu,sd));formula=r'P(X\le x)=\Phi((x-\mu)/\sigma)'
            else:
                if step==0:add('Mean μ',mu);add('Standard deviation σ',sd)
                elif step==1:add('z-score',(v-mu)/sd);formula=r'z=\frac{x-\mu}{\sigma}'
                elif step==2:add('P(X ≤ x)',stats.norm.cdf(v,mu,sd));formula=r'P(X\le x)=\Phi((x-\mu)/\sigma)'
            if step==2:
                xx=np.linspace(mu-4*sd,mu+4*sd,200);fig,ax=plt.subplots();ax.plot(xx,stats.norm.pdf(xx,mu,sd));ax.fill_between(xx,stats.norm.pdf(xx,mu,sd),where=(xx<=v),alpha=.25);ax.set(xlabel='Measured value',ylabel='Probability density')
            meaning='A normal distribution may describe measurements clustered around a center in a roughly symmetric bell shape. A z-score expresses distance in standard deviations. Probability is area under the curve.'
        else:
            rate0,t0=EXP_CASES[choice-3]
            rate=st.number_input('Event rate λ per unit time',min_value=.001,value=rate0,key=f'rate_{casekey}')
            t=st.number_input('Waiting time threshold t',min_value=0.,value=t0,key=f't_{casekey}')
            if mode=='group' and scenario_index is not None:
                if step==0:add('Event rate λ',rate)
                elif step==1:add('Mean waiting time (1/λ)',1/rate);formula=r'E(T)=1/\lambda'
                else:add('P(wait > t)',stats.expon.sf(t,scale=1/rate));formula=r'P(T>t)=e^{-\lambda t}'
            else:
                if step==3:add('Rate per unit time',rate);add('Mean wait',1/rate)
                elif step>=4:add('P(wait > t)',stats.expon.sf(t,scale=1/rate));formula=r'P(T>t)=e^{-\lambda t}'
            if (scenario_index is not None and mode=='group' and step==2) or (scenario_index is None and step>=4):
                xx=np.linspace(0,max(15,t*2),100);fig,ax=plt.subplots();ax.plot(xx,stats.expon.pdf(xx,scale=1/rate));ax.set(xlabel='Waiting time',ylabel='Probability density')
            meaning='An exponential distribution describes time until the next arrival when events occur independently at an approximately steady average rate; it is not suitable for all waiting times.'
    elif week==7:
        n=st.slider('Observations per sample',2,150,10,key=f'samplesize_{key}');reps=st.slider('Number of repeated samples',20,2000,300,step=20,key=f'reps_{key}')
        if step==0:add('Sample size',n);add('Population mean',np.mean(x))
        else:
            rng=np.random.default_rng(331);means=np.mean(rng.choice(x,size=(reps,n),replace=True),axis=1)
            if step>=1:add('Mean of sample means',np.mean(means))
            if step>=2:add('Simulated standard error',np.std(means,ddof=1))
            if step>=3:add('Theoretical SE (using dataset SD)',np.std(x,ddof=1)/np.sqrt(n));formula=r'SE(\bar X)=\sigma/\sqrt{n}'
            fig,ax=plt.subplots();ax.hist(means,bins=20,edgecolor='white');ax.set(xlabel='Repeated sample means',ylabel='Frequency')
        meaning='Individual observations vary more than their averages. Larger random samples generally reduce variation in sample means; their shape often approaches normality under appropriate conditions.'
    elif week==9:
        confidence=st.selectbox('Confidence level',[.90,.95,.99],index=1,key=f'conf_{key}');n=len(x);mean=np.mean(x);sd=np.std(x,ddof=1);se=sd/np.sqrt(n);critical=stats.t.ppf((1+confidence)/2,n-1);margin=critical*se
        if step==0:add('n',n);add('Sample mean',mean)
        elif step==1:add('Sample SD',sd);add('SE',se);formula=r'SE=s/\sqrt{n}'
        elif step==2:add('t critical',critical);add('Degrees of freedom',n-1)
        else:add('Lower limit',mean-margin);add('Upper limit',mean+margin);add('Margin of error',margin);formula=r'\bar x\pm t^*_{n-1}\frac{s}{\sqrt n}'
        meaning='This method gives a plausible range for a population mean across repeated sampling procedures. It relies on reasonable sampling and distribution conditions; it is not the probability that this fixed interval contains a changing parameter.'
    elif week==10:
        claim=st.number_input('Claimed population mean μ₀',value=float(round(np.mean(x),1)),key=f'claim_{key}')
        method=st.radio('Which standard deviation information do you have?',
                        ['Population SD unknown: t test','Population SD known: z test'],horizontal=True,key=f'method_{key}')
        alpha=st.selectbox('Significance level',[.01,.05,.10],index=1,key=f'alpha_{key}')
        n=len(x);mean=np.mean(x);s=np.std(x,ddof=1)
        known='SD known' in method
        sigma=st.number_input('Known population standard deviation σ (must be justified)',min_value=.0001,value=float(max(s,.001)),key=f'sigma_{key}') if known else None
        standard_error=(sigma if known else s)/np.sqrt(n)
        test_stat=(mean-claim)/standard_error if standard_error>0 else np.nan
        pv=2*stats.norm.sf(abs(test_stat)) if known else 2*stats.t.sf(abs(test_stat),n-1)
        if step==0:add('Claimed mean under H₀',claim)
        elif step==1:add('Sample mean',mean);add('Standard error',standard_error);formula=r'SE=\sigma/\sqrt n' if known else r'SE=s/\sqrt n'
        elif step==2:add('z statistic' if known else 't statistic',test_stat);formula=r'z=\frac{\bar x-\mu_0}{\sigma/\sqrt n}' if known else r't=\frac{\bar x-\mu_0}{s/\sqrt n}'
        elif step==3:add('Two-sided p-value',pv)
        else:
            add('p-value',pv);add('Significance level',alpha)
            decision_text=('Reject H₀ at the selected significance level.' if pv<alpha else 'Do not reject H₀ at the selected significance level.')
        meaning=('H₀: population mean equals the claimed mean; H₁: it differs. The z test needs a truly known population SD. ' if known else 'H₀: population mean equals the claimed mean; H₁: it differs. The t test estimates SD from the sample. ')+ 'A p-value measures how unusual results this extreme would be if H₀ were true. Not rejecting H₀ does not prove it.'
    elif week==11:
        paired=st.radio('Study design',['Paired: same individuals','Independent samples'],horizontal=True,key=f'paired_{key}')=='Paired: same individuals'
        if paired:
            nums=[c for c in cols if c!=xname]
            if not nums:return st.warning('Paired comparisons need two different numerical measurements.')
            _valid_single_choice(f'other_{key}',nums)
            other=st.selectbox('Second measurement on the same individuals',nums,format_func=nice,key=f'other_{key}')
            pairs=df[[xname,other]].dropna();a=pairs[xname].to_numpy();b=pairs[other].to_numpy()
            if len(a)<3:return st.warning('At least three complete pairs are needed.')
            stat,p=stats.ttest_rel(a,b)
        else:
            categories=[c for c in df.columns if c!=xname and df[c].nunique(dropna=True)==2]
            if not categories:return st.warning('An independent-group comparison needs a dataset with a category defining two separate groups.')
            _valid_single_choice(f'groups_{key}',categories)
            category=st.selectbox('Variable defining the two independent groups',categories,format_func=nice,key=f'groups_{key}')
            prepared=df[[xname,category]].dropna()
            keys=prepared[category].unique().tolist()
            a=prepared.loc[prepared[category]==keys[0],xname].to_numpy();b=prepared.loc[prepared[category]==keys[1],xname].to_numpy()
            if min(len(a),len(b))<2:return st.warning('Each independent group needs at least two measurements.')
            stat,p=stats.ttest_ind(a,b,equal_var=False)
            st.caption(f'Compare {keys[0]} (n={len(a)}) with {keys[1]} (n={len(b)}). Confirm that the groups really consist of independent observations.')
        if step==0:add('Number of observations in first group',len(a));add('Number in second group',len(b))
        elif step==1:add('First mean',np.mean(a));add('Second mean',np.mean(b));add('Difference',np.mean(a)-np.mean(b))
        else:
            add('Test statistic',stat);add('Two-sided p-value',p)
            formula=r't_{paired}=\frac{\overline{d}}{s_d/\sqrt n}' if paired else r't_{Welch}=\frac{\bar x_1-\bar x_2}{\sqrt{s_1^2/n_1+s_2^2/n_2}}'
        meaning='Use a paired test when both measurements come from the same individual. Use Welch’s independent-groups test when each observation belongs to just one unrelated group. Statistical evidence need not imply a large or important effect.'
    elif week==12:
        alternatives=[c for c in cols if c!=xname]
        if not alternatives:return st.warning('Please choose a dataset with at least two numerical variables.')
        _valid_single_choice(f'other_{key}',alternatives)
        other=st.selectbox('Second numerical variable',alternatives,format_func=nice,key=f'other_{key}')
        pair=df[[xname,other]].dropna();a=pair[xname].to_numpy();b=pair[other].to_numpy()
        if len(a)<3:return st.warning('At least three complete pairs needed.')
        if step>=1:add('Pearson r',stats.pearsonr(a,b).statistic);formula=r'r=\frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2\sum(y_i-\bar y)^2}}'
        if step>=2:add('Spearman ρ',stats.spearmanr(a,b).statistic)
        if step>=3:add('Kendall τ',stats.kendalltau(a,b).statistic)
        fig,ax=plt.subplots();ax.scatter(a,b,alpha=.7);ax.set(xlabel=nice(xname),ylabel=nice(other))
        if step==4 and np.std(a)>0:
            slope,intercept=np.polyfit(a,b,1);xx=np.linspace(np.min(a),np.max(a),100);ax.plot(xx,slope*xx+intercept,color='darkorange',label='Least-squares line');ax.legend();add('Line slope',slope);add('Line intercept',intercept);formula=r'\hat y=b_0+b_1 x'
        meaning='Pearson measures linear association; Spearman measures ranked monotonic association; Kendall summarizes concordant versus discordant pairs. A fitted line is a descriptive tool, not evidence of cause.'
    elif week==13:
        predictors=[c for c in cols if c!=xname]
        if not predictors:return st.warning('Please choose a dataset with at least two numerical variables.')
        _valid_single_choice(f'pred_{key}',predictors)
        pred=st.selectbox('Predictor variable',predictors,format_func=nice,key=f'pred_{key}')
        additional=[c for c in predictors if c!=pred]
        _valid_multiple_choices(f'others_{key}',additional)
        chosen=st.multiselect('Additional predictors for multiple regression',additional,default=additional[:1],format_func=nice,key=f'others_{key}')
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
        d=df[[xname,pred]+chosen].dropna();y=d[xname].to_numpy();reg=LinearRegression().fit(d[[pred]],y);fit=reg.predict(d[[pred]])
        if step==0:add('Observations',len(d));add('Predictor',1)
        elif step==1:add('Intercept',reg.intercept_);add('Slope',reg.coef_[0]);formula=r'\hat y=b_0+b_1 x'
        elif step==2:
            add('Simple regression R²',r2_score(y,fit));add('MAE',mean_absolute_error(y,fit));add('RMSE',np.sqrt(mean_squared_error(y,fit)))
        else:
            if chosen:
                multi=LinearRegression().fit(d[[pred]+chosen],y);predict=multi.predict(d[[pred]+chosen]);add('Multiple regression R²',r2_score(y,predict));add('Multiple regression MAE',mean_absolute_error(y,predict));add('Multiple regression RMSE',np.sqrt(mean_squared_error(y,predict)))
            else:st.info('Select an additional predictor to fit the multiple regression model.')
        fig,ax=plt.subplots();ax.scatter(d[pred],y,alpha=.6);order=np.argsort(d[pred].to_numpy());ax.plot(d[pred].to_numpy()[order],fit[order],color='darkorange');ax.set(xlabel=nice(pred),ylabel=nice(xname))
        meaning='R² measures in-sample explained variation; MAE is typical absolute error and RMSE penalizes larger errors more. Compare models on unseen data before claiming one predicts better.'
    elif week==14:
        categories=[c for c in df.columns if c!=xname and df[c].nunique(dropna=True)>=3 and df[c].nunique(dropna=True)<=20]
        if not categories:return st.warning('Choose a dataset with a category containing at least three groups.')
        _valid_single_choice(f'category_{key}',categories)
        group=st.selectbox('Grouping category',categories,format_func=nice,key=f'category_{key}');groups=[v[xname].dropna().to_numpy() for _,v in df.groupby(group) if len(v[xname].dropna())>=2]
        if len(groups)<3:return st.warning('At least three groups with two measurements each are required.')
        labels=[str(k) for k,v in df.groupby(group) if len(v[xname].dropna())>=2]
        if step==0:add('Groups',len(groups));add('Observations',sum(map(len,groups)))
        elif step==1:
            for label,arr in zip(labels,groups):add(f'{label} mean',np.mean(arr))
        else:
            f,p=stats.f_oneway(*groups);add('ANOVA F',f);add('p-value',p);formula=r'F=\frac{MS_{between}}{MS_{within}}'
        fig,ax=plt.subplots();ax.bar(labels,[np.mean(a) for a in groups]);ax.set(xlabel=nice(group),ylabel=f'Mean {nice(xname)}');ax.tick_params(axis='x',rotation=25)
        meaning='ANOVA examines evidence that at least one population group mean differs. Its p-value does not identify which groups differ. Check independence, spread, and residual assumptions.'
    # One-step teaching mode: changing an input locks the previous calculation.
    tracked=student_input_values(st.session_state,key)
    # Include the currently chosen question and parameters even on widgets with a case-specific key.
    # Internal navigation, reveal button state, and downloads are deliberately excluded.
    fingerprint=result_fingerprint(week,mode,assigned_part,dataset,xname,step,st.session_state)
    revealkey=f'guided_reveal_{key}'
    revealed=st.session_state.get(revealkey)==fingerprint
    # Editing inputs after finishing requires recalculating the final answer,
    # but does NOT send the student back through earlier steps.
    if mode=='class' and step==len(tasks)-1 and not revealed:
        st.session_state[f'guided_done_{week}_class']=False
    if not revealed:
        if fig is not None:plt.close(fig)
        if st.button('Calculate and explain',type='primary',key=f'revealbtn_{key}_{step}'):
            st.session_state[revealkey]=fingerprint;st.rerun()
    else:
        if week==1 and activity_step==0 and df is not None:
            st.dataframe(shown_df(df.head(7)),hide_index=True,use_container_width=True)
        if formula:st.latex(formula)
        if comparison is not None:
            st.markdown("**Binomial versus Poisson — when should we use each?**")
            st.dataframe(comparison,hide_index=True,use_container_width=True)
        if results:
            for label,v in results:st.write(f'**{label}:** {v}')
        if decision_text:st.write('**Decision:** '+decision_text)
        record_id=None
        if mode=='group':
            # Include all selected inputs so re-running the same group question
            # with different variables, confidence levels or thresholds retains
            # separate findings in the notebook instead of overwriting them.
            record_id=evidence_key(week,assigned_part or 'General analysis',dataset or 'Scenario',xname,step,tracked)
        if fig is not None:_chart(fig,week,plotkey,record_id)
        st.info('**What the result means:** '+meaning)
        if mode=='group':
            data=st.session_state.setdefault(f'group_evidence_{week}',{})
            data[record_id]={
                'question':assigned_part or 'Group research',
                'step':step+1,'step_title':tasks[step],
                'results':dict(results),'formula':formula,
                'interpretation_hint':meaning,'variable':nice(xname) if xname else 'Chance experiment','dataset':dataset or 'Scenario',
                'scenario':EXAMPLES[week][scenario_index] if scenario_index is not None and week in EXAMPLES else '',
            }
            if results:
                st.download_button('Download these calculated results (CSV)',pd.DataFrame(results,columns=['Statistic','Value']).to_csv(index=False).encode(),file_name=f'MTH331_Week{week}_Step{step+1}.csv',mime='text/csv',key=f'csv_{key}_{step}')
    left,right=st.columns(2)
    with left:
        if st.button('← Previous step',disabled=step==0,key=f'prev_{key}'):
            st.session_state[stepkey]=step-1;st.rerun()
    with right:
        if step<len(tasks)-1:
            if st.button('✓ Complete this step →',type='primary',disabled=not revealed,key=f'next_{key}'):
                st.session_state[stepkey]=step+1;st.rerun()
        elif revealed:
            if mode=='class':
                if st.button('✓ Finish Wednesday Lab',type='primary',key=f'finish_{key}'):
                    st.session_state[f'guided_done_{week}_class']=True;st.rerun()
                if st.session_state.get(f'guided_done_{week}_class'):
                    st.success('Wednesday practice complete. Continue to What We Learned Today below.')
            else:
                st.success('This analysis is complete. Choose another assigned question or another variable to add more evidence, then complete the notebook.')
            if st.button('↻ Restart this analysis',key=f'reset_{key}'):
                st.session_state[stepkey]=0
                st.session_state[revealkey]=''
                if mode=='class':st.session_state[f'guided_done_{week}_class']=False
                st.rerun()
        else:
            st.caption('Reveal the final calculation to complete the activity.')
