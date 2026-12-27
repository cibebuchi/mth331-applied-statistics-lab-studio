"""MATH 331 Applied Statistics Lab Studio. Run: streamlit run app.py"""
from __future__ import annotations
import io
import json
import math
from pathlib import Path
from datetime import datetime

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import streamlit as st

from lessons import WEEKS, GLOSSARY, bank_for_week
from course_guidance import MOTIVATION, CONCLUSIONS, validate as validate_guidance
from question_studio import show_question_lab, WEEK_LABS
from guided_studio import guided_lab
from group_studio import group_page, RESEARCH_QUESTIONS
from data_practice import practice as data_practice
import stats_engine as eng
from visual_studio import nice, shown_df, numeric_cols as measured_cols, category_cols as group_cols, full_intro_lab, interactive_chart, dataset_overview, variable_summary, grouped_statistics, download_chart

HERE=Path(__file__).resolve().parent
DATA=HERE/'data'
MANIFEST=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'))

st.set_page_config(page_title='MATH 331 Statistical Lab Studio',page_icon='📊',layout='centered',initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container {max-width:950px; padding-top:1.8rem;}
h1,h2,h3 {letter-spacing:-.025em;}
div[data-testid="stMetric"] {background:#f3f7fb;padding:.9rem;border-radius:.65rem;}
[data-testid="stSidebar"] {background:#f7f9fc;}
@media (prefers-color-scheme: dark) { div[data-testid="stMetric"] {background:#202c3a;} [data-testid="stSidebar"] {background:#17202c;} }
</style>''',unsafe_allow_html=True)


def fmt(x,d=3):
    if isinstance(x,(bool,np.bool_)): return 'Yes' if x else 'No'
    if x is None:return 'not applicable'
    if isinstance(x,(int,np.integer)):return f'{x:,}'
    if isinstance(x,(float,np.floating)):
        if not np.isfinite(x):return 'undefined'
        return f'{float(x):,.{d}f}'
    return str(x)


def explain(term,comment=None):
    desc=GLOSSARY.get(term,term)
    st.caption(f'**{term.title()}:** {desc}' + (f' **Here:** {comment}' if comment else ''))



def result_value(label,value,meaning=None,decimals=3):
    st.metric(nice(label),fmt(value,decimals))
    if meaning:st.caption(meaning)


def plot_and_download(fig,week,track,caption,table=None):
    fig.tight_layout()
    st.pyplot(fig,clear_figure=False,use_container_width=True)
    buf=io.BytesIO()
    fig.savefig(buf,format='png',dpi=180,bbox_inches='tight',facecolor='white')
    buf.seek(0)
    st.download_button('⬇ Download this chart (PNG)',buf.getvalue(),file_name=f'math331_w{week}_{track}_chart.png',mime='image/png',key=f'chart_{week}_{track}_{caption[:18]}')
    if table is not None and not table.empty:
        st.download_button('⬇ Download calculated table (CSV)',shown_df(table).to_csv(index=False).encode('utf-8'),
                           file_name=f'math331_w{week}_{track}_results.csv',mime='text/csv',key=f'table_{week}_{track}_{caption[:18]}')
    plt.close(fig)
    return buf.getvalue()


def create_plot(xlabel='Value',ylabel='Number of observations'):
    fig,ax=plt.subplots(figsize=(8,4),facecolor='white')
    ax.set_xlabel(xlabel);ax.set_ylabel(ylabel)
    ax.grid(axis='y',alpha=.17)
    return fig,ax


def make_record(week,track,ds,metrics,summary,chart_bytes=None,method=None):
    record={'week':week,'track':track,'dataset':nice(ds),'method':method or WEEKS[week]['title'],'metrics':{nice(k):fmt(v,5) for k,v in metrics.items()},'interpretation':summary,'chart_png':chart_bytes}
    st.session_state[f'record_{week}_{track}']=record
    if track=='student':
        st.success('Analysis ready. Visit My Notebook to write your own interpretation and prepare your Friday slides.')
    return record


def interpret_box(summary,limitation=None):
    st.success('**How to interpret this result:** '+summary)
    if limitation:st.caption('**Remember:** '+limitation)


# Dataset availability is limited to sources suitable for the week's methods. The
# instructor can select any appropriate built-in dataset and tell groups which one to use.
DATASET_OPTIONS={
 1:['student_demo','student_assignment','iris_real','wine_real','purchase_demo','purchase_assignment','paired_demo','paired_assignment','bike_demo','bike_assignment','factory_demo','factory_assignment','diabetes_real'],
 2:['student_demo','student_assignment','iris_real','wine_real','paired_demo','paired_assignment','bike_demo','bike_assignment','purchase_demo','purchase_assignment','diabetes_real'],
 4:['purchase_demo','purchase_assignment'],
 6:['student_demo','student_assignment','iris_real','wine_real','bike_demo','bike_assignment'],
 7:['student_demo','student_assignment','iris_real','wine_real','bike_demo','bike_assignment','diabetes_real'],
 9:['student_demo','student_assignment','iris_real','wine_real','bike_demo','bike_assignment','diabetes_real'],
 10:['student_demo','student_assignment','iris_real','wine_real','bike_demo','bike_assignment','diabetes_real'],
 11:['paired_demo','paired_assignment','student_demo','student_assignment','iris_real','wine_real'],
 12:['iris_real','wine_real','student_demo','student_assignment','bike_demo','bike_assignment','diabetes_real'],
 13:['bike_demo','bike_assignment','student_demo','student_assignment','iris_real','wine_real','diabetes_real'],
 14:['iris_real','wine_real','student_demo','student_assignment'],
}
FRIENDLY_DATA={
 'student_demo':'Student practice: set 1 (simulated)',
 'student_assignment':'Student practice: set 2 (simulated)',
 'purchase_demo':'Customer purchases: set 1 (simulated)',
 'purchase_assignment':'Customer purchases: set 2 (simulated)',
 'paired_demo':'Before and after scores: set 1 (simulated)',
 'paired_assignment':'Before and after scores: set 2 (simulated)',
 'bike_demo':'Bicycle trips and weather: set 1 (simulated)',
 'bike_assignment':'Bicycle trips and weather: set 2 (simulated)',
 'factory_demo':'Manufacturing measurements: set 1 (simulated)',
 'factory_assignment':'Manufacturing measurements: set 2 (simulated)',
 'iris_real':'Iris flower measurements (observed)',
 'wine_real':'Wine chemistry measurements (observed)',
 'diabetes_real':'Medical research dataset (observed, standardized variables)',
}

def choose_dataset(week,track,key):
    info=WEEKS[week]
    default=info['demo'] if track=='demo' else info['assignment']
    names=DATASET_OPTIONS.get(week,[default])
    if default not in names:names=[default]+names
    st.markdown('#### Select your dataset')
    st.caption('Use the dataset selected for your class or group.')
    options=list(dict.fromkeys(names))
    choices=options+['upload']
    selected=st.selectbox('Built-in dataset or your own file',choices,index=choices.index(default),
        format_func=lambda d:FRIENDLY_DATA.get(d,'Upload a CSV or Excel file') if d!='upload' else 'Upload a CSV or Excel file',
        key=f'{key}_src')
    if selected=='upload':
        upload=st.file_uploader('Upload CSV or Excel (.xlsx), maximum 5 MB',type=['csv','xlsx'],key=f'{key}_upload')
        if upload is None:
            st.info('Select a file to begin, or use any built-in dataset above.');return None,'No dataset selected'
        if upload.size>5*1024*1024:
            st.error('The file exceeds the 5 MB classroom limit.');return None,'File too large'
        try:frame=pd.read_csv(upload) if upload.name.lower().endswith('.csv') else pd.read_excel(upload)
        except Exception as exc:
            st.error(f'This file could not be opened: {exc}');return None,'File error'
        if frame.empty:st.error('The uploaded file contains no rows.');return None,'Empty file'
        if len(frame)>5000:st.error('Please use a file with 5,000 or fewer observations. Larger files can make classroom resampling too slow or exceed memory.');return None,'Too many observations'
        st.caption('Do not upload identifiable student records or sensitive personal information.')
        return frame,upload.name
    meta=MANIFEST[selected]
    frame=pd.read_csv(DATA/(selected+'.csv'))
    st.caption(f"**{'Real observed data' if meta['kind']=='real' else 'Simulated teaching data'}:** {meta['description']} **Source:** {meta['source']}.")
    return frame,FRIENDLY_DATA[selected]


def numeric_cols(df):
    return measured_cols(df)


def pick_numeric(df,label,key,preferred=None):
    cols=numeric_cols(df)
    if not cols:st.error('No suitable numerical measurement was found. Try another dataset.');return None
    index=cols.index(preferred) if preferred in cols else 0
    return st.selectbox(label,cols,index=index,format_func=nice,key=key)


def draw_analysis(week,track):
    key=f'w{week}_{track}'
    # Learning outcomes and motivation are shown once under Today's Class.
    # This page opens directly at the selected dataset and exercise.
    if week==14:
        quality_part=st.radio('Choose the activity', ['Part A: Compare three group means (ANOVA)', 'Part B: Statistical quality control'],horizontal=True,key=key+'part')
        if quality_part.startswith('Part B'):
            default_factory='factory_demo' if track=='demo' else 'factory_assignment'
            ds=st.selectbox('Manufacturing dataset', ['factory_demo','factory_assignment'],index=['factory_demo','factory_assignment'].index(default_factory),format_func=lambda d:FRIENDLY_DATA[d],key=key+'_factory')
            df=pd.read_csv(DATA/(ds+'.csv'))
            st.caption(MANIFEST[ds]['description']+' (simulated classroom data)')
        else:
            df,ds=choose_dataset(week,track,key)
    else:
        df,ds=choose_dataset(week,track,key) if WEEKS[week]['demo'] else (None,'Built-in probability simulation')
    if WEEKS[week]['demo'] and df is None:return
    if df is not None:
        with st.expander('See the data and what each column means',expanded=False):
            st.dataframe(shown_df(df.head(10)),use_container_width=True,hide_index=True)
            st.caption(f'{len(df):,} observations • {len(df.columns)} variables. Missing values are not silently invented.')
            st.download_button('Download selected dataset (CSV)',shown_df(df).to_csv(index=False).encode('utf-8'),file_name=f'math331_{ds}.csv',mime='text/csv',key=f'{key}_data')
    metrics={};summary='';chart=None;details=None;method=WEEKS[week]['title']
    try:
        if week==1:
            chart=full_intro_lab(df,key)
            nums=numeric_cols(df)
            cats=group_cols(df)
            metrics={'observations':len(df),'numerical_variables':len(nums),'categorical_variables':len(cats)}
            summary=f'This dataset contains {len(df)} observations, {len(nums)} measured numerical variables, and {len(cats)} short categorical variables. Choose charts based on the variable type and discuss what the patterns show.'
        elif week==2:
            st.caption('Use the dropdown to analyze any numerical measurement. The calculation updates when you change your selection.')
            col=pick_numeric(df,'Numerical variable',key+'col','exam_score')
            if col is None:return
            values=eng.numeric(df,col);metrics=eng.descriptive(values)
            result_value('Mean',metrics['mean'],'Sum of scores ÷ number of scores.')
            a,b=st.columns(2)
            with a:result_value('Median',metrics['median'],'Middle score after sorting.')
            with b:result_value('Sample standard deviation',metrics['sample_sd'],'Scale of variation around the mean, in the same units as the measurement.')
            c,d=st.columns(2)
            with c:result_value('Sample variance',metrics['sample_variance'],'Average squared distance from the sample mean, adjusted for estimating that mean.')
            with d:result_value('Range',metrics['range'],'Largest value minus smallest value.')
            st.caption(f'**Mode:** {fmt(metrics["mode"])} (a most frequently observed value). **Minimum:** {fmt(metrics["minimum"])}. **Maximum:** {fmt(metrics["maximum"])}.')
            with st.expander('See the other values and formulas'):
                st.latex(r'\bar{x}=\frac{\sum x_i}{n}')
                st.latex(r's^2=\frac{\sum (x_i-\bar{x})^2}{n-1}')
                explain('sample variance');explain('sample standard deviation')
                st.dataframe(pd.DataFrame({'Measure':[nice(c) for c in metrics],'Value':list(metrics.values())}),hide_index=True)
            fig,ax=create_plot(nice(col),'Number of observations');ax.hist(values,bins=12,edgecolor='white');ax.axvline(metrics['mean'],linewidth=2,label='Mean');ax.axvline(metrics['median'],linewidth=2,linestyle='--',label='Median');ax.legend()
            summary=f'The sample mean is {fmt(metrics["mean"])} and the median is {fmt(metrics["median"])}. The sample standard deviation is {fmt(metrics["sample_sd"])} in the units of {nice(col)}. Greater standard deviation means greater variation.'
            chart=plot_and_download(fig,week,track,'Descriptive statistics')
            with st.expander('Compare several numerical variables and their groups',expanded=False):
                variable_summary(df,key+'_extra')
                grouped_statistics(df,key+'_compare')
                interactive_chart(df,key+'_extra_charts',chart_types=['Boxplot','Boxplots by category','Average by category','Histogram'])
        elif week==3:
            kind=st.radio('Experiment',['Coin toss: count heads','Die roll: count even results'],horizontal=True,key=key+'experiment',index=0 if track=='demo' else 1)
            n=st.slider('Number of independent trials',10,2000,100 if track=='demo' else 180,step=10,key=key+'trials')
            seed=st.number_input('Reproducible simulation seed',min_value=1,max_value=100000,value=331 if track=='demo' else 2027,key=key+'seed')
            rng=np.random.default_rng(seed)
            if kind.startswith('Coin'):
                sample=rng.choice([0,1],size=n);prob=.5;label='Heads'
            else:
                sample=rng.integers(1,7,size=n);sample=np.isin(sample,[2,4,6]).astype(int);prob=.5;label='Even results'
            observed=float(sample.mean());metrics={'trials':n,'theoretical_probability':prob,'observed_proportion':observed,'absolute_difference':abs(observed-prob)}
            result_value('Expected probability',prob,'Based on fair independent outcomes.')
            result_value('Observed proportion',observed,'Number of successful trials divided by total trials.')
            fig,ax=create_plot('Probability','Proportion');ax.bar(['Theory','Observed'],[prob,observed]);ax.set_ylim(0,1)
            summary=f'{label} occurred {int(sample.sum())} times in {n} trials. Experimental probability {fmt(observed)} need not equal theoretical probability {fmt(prob)} in a finite simulation.'
            chart=plot_and_download(fig,week,track,'Probability simulation')
        elif week==4:
            cols=group_cols(df)
            if len(cols)<2:st.error('Select data with two categorical variables.');return
            a_col=st.selectbox('Event A: variable',cols,index=cols.index('purchased') if 'purchased' in cols else 0,format_func=nice,key=key+'ac')
            bcols=[c for c in cols if c!=a_col]
            b_col=st.selectbox('Event B: variable (different)',bcols,index=bcols.index('newsletter') if 'newsletter' in bcols else 0,format_func=nice,key=key+'bc')
            a_val=st.selectbox('Event A occurs when',sorted(df[a_col].dropna().unique().tolist()),key=key+'av')
            b_val=st.selectbox('Event B occurs when',sorted(df[b_col].dropna().unique().tolist()),key=key+'bv')
            metrics=eng.conditional(df,a_col,a_val,b_col,b_val)
            st.latex(r'P(A\mid B)=\frac{P(A\cap B)}{P(B)}')
            explain('conditional probability','Read P(A given B) as A among the observations already in group B.')
            st.markdown('**First examine the event frequencies:**')
            st.caption(f'P(A) = {fmt(metrics["P(A)"])}; P(B) = {fmt(metrics["P(B)"])}; P(A and B) = {fmt(metrics["P(A and B)"])}. Joint probability counts observations where both conditions hold.')
            c1,c2=st.columns(2)
            with c1: result_value('P(A given B)',metrics['P(A given B)'],'Condition on B.')
            with c2: result_value('P(B given A)',metrics['P(B given A)'],'Reverse the condition.')
            details=pd.crosstab(df[a_col],df[b_col]).reset_index()
            fig,ax=create_plot('Conditional probability','Probability');ax.bar(['P(A|B)','P(B|A)'],[metrics['P(A given B)'],metrics['P(B given A)']]);ax.set_ylim(0,1)
            summary=f'Among observations where {nice(b_col)} = {b_val}, the probability that {nice(a_col)} = {a_val} is {fmt(metrics["P(A given B)"])}. Reversing the condition gives {fmt(metrics["P(B given A)"])}; these are different questions.'
            chart=plot_and_download(fig,week,track,'Conditional probability',details)
            with st.expander('Additional practice: expected value and variance of spending',expanded=False):
                cols=[c for c in numeric_cols(df) if c not in ('customer_id',)]
                if cols:
                    chosen=st.selectbox('Choose the measured amount',cols,format_func=nice,key=key+'_expectation')
                    vals=pd.to_numeric(df[chosen],errors='coerce').dropna()
                    if len(vals)>=2:
                        st.metric('Observed mean (estimated expected value)',fmt(vals.mean()))
                        st.metric('Sample variance',fmt(vals.var(ddof=1)))
                        st.caption('The mean estimates the long-run average amount, under representative sampling. Variance describes squared deviations around that average. The sample variance uses a divisor of n − 1.')
        elif week==5:
            st.markdown('#### Binomial: fixed number of trials')
            c1,c2,c3=st.columns(3)
            with c1:n=st.number_input('Trials (n)',2,60,3 if track=='demo' else 10,key=key+'bn')
            with c2:p=st.number_input('Success probability (p)',0.01,0.99,0.5 if track=='demo' else 0.35,step=.05,key=key+'bp')
            with c3:k=st.number_input('Number of successes (k)',0,int(n),min(2,int(n)),key=key+'bk')
            st.markdown('#### Poisson: events per interval')
            c1,c2=st.columns(2)
            with c1:lam=st.number_input('Average events per interval (λ)',0.1,30.0,2.0 if track=='demo' else 4.0,step=.5,key=key+'lam')
            with c2:kp=st.number_input('Events to calculate (k)',0,60,3,key=key+'pk')
            metrics=eng.discrete(n,p,k,lam,kp)
            st.latex(r'P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}')
            st.caption('n = trials, k = counted successes, p = probability of success on each independent trial.')
            result_value('Binomial probability: exactly k successes',metrics['binomial_exact'],'Chance of exactly the selected number of successes.')
            st.caption(f'The expected number of binomial successes is n × p = {fmt(metrics["binomial_mean"])}. This is an average across repeated experiments, not necessarily an outcome of one experiment.')
            result_value('Poisson probability: exactly k events',metrics['poisson_exact'],'Chance of exactly the selected number of events in the stated interval.')
            explain('expected count')
            fig,ax=create_plot('Number of successes','Probability');xx=np.arange(n+1);ax.bar(xx,stats.binom.pmf(xx,n,p));ax.set_title('Binomial probability distribution')
            summary=f'With n={n} trials and success probability p={fmt(p,2)}, the chance of exactly {k} successes is {fmt(metrics["binomial_exact"],4)}. Poisson with λ={fmt(lam,2)} gives P(X={kp})={fmt(metrics["poisson_exact"],4)}.'
            chart=plot_and_download(fig,week,track,'Binomial probabilities')
            st.markdown('#### Poisson distribution: visualize event counts')
            fig2,ax2=create_plot('Events per interval','Probability');xx=np.arange(0,max(12,int(lam+4*np.sqrt(lam))+1));ax2.bar(xx,stats.poisson.pmf(xx,lam));ax2.set_title('Poisson probability distribution')
            plot_and_download(fig2,week,track,'Poisson probabilities')
            st.caption('The bars show the modeled probabilities for counts of events in one interval. λ is the expected event count in that interval.')
        elif week==6:
            st.caption('The normal curve is a mathematical model, not an automatic claim that raw scores are normally distributed.')
            col=pick_numeric(df,'Numerical variable for the normal model',key+'normal_col','exam_score')
            if col is None:return
            values=eng.numeric(df,col);mu=float(values.mean());sigma=float(values.std(ddof=1))
            x=st.number_input('Score threshold x',value=80.0 if track=='demo' else 75.0,step=1.0,key=key+'x')
            rate=st.number_input('Exponential rate λ (events per minute)',min_value=.01,max_value=5.0,value=.25 if track=='demo' else .4,step=.05,key=key+'rate')
            t=st.number_input('Waiting time t (minutes)',min_value=0.,max_value=100.,value=5.,step=1.,key=key+'time')
            metrics=eng.continuous(mu,sigma,x,rate,t)
            st.latex(r'z=\frac{x-\mu}{\sigma}')
            st.caption('x = chosen score; μ = sample mean used to illustrate the model; σ = sample SD used as the illustrative normal-model spread.')
            result_value('z-score',metrics['z'],'Standard deviations above (positive) or below (negative) the mean.')
            result_value('P(score ≤ x) under normal model',metrics['P(X<=x)'],'The shaded area to the left of x; model-based, not an exact empirical proportion.')
            result_value('P(wait ≤ t) under exponential model',metrics['P(wait<=t)'],'Modeled chance the next event happens within the selected time.')
            fig,ax=create_plot(nice(col),'Probability density');xs=np.linspace(mu-4*sigma,mu+4*sigma,400);ys=stats.norm.pdf(xs,mu,sigma);ax.plot(xs,ys);ax.fill_between(xs,ys,where=xs<=x,alpha=.3);ax.axvline(x,linestyle='--');ax.set_title('Normal model: shaded probability P(score ≤ x)')
            summary=f'At x={fmt(x)}, z={fmt(metrics["z"])} and the normal-model probability below x is {fmt(metrics["P(X<=x)"])}. An exponential rate of {fmt(rate)} per minute gives a probability of {fmt(metrics["P(wait<=t)"])} of waiting no more than {fmt(t)} minutes.'
            chart=plot_and_download(fig,week,track,'Normal distribution')
            st.markdown('#### Exponential waiting-time curve')
            fig2,ax2=create_plot('Waiting time (minutes)','Probability density')
            xx=np.linspace(0,max(15,3/rate),250)
            ax2.plot(xx,stats.expon.pdf(xx,scale=1/rate))
            ax2.fill_between(xx,stats.expon.pdf(xx,scale=1/rate),where=xx<=t,alpha=.3)
            plot_and_download(fig2,week,track,'Exponential waiting times')
            st.caption('The shaded area is the modeled probability of waiting up to the chosen time. The rate is assumed constant for this example.')
        elif week==7:
            col=pick_numeric(df,'Numerical measurement to sample',key+'col','exam_score')
            if col is None:return
            n1=st.slider('Small sample size',3,25,8 if track=='demo' else 10,key=key+'n1')
            n2=st.slider('Larger sample size',26,90,40 if track=='demo' else 55,key=key+'n2')
            reps=st.slider('Repeated samples',100,1500,400,step=100,key=key+'reps')
            a,ma=eng.sampling(df[col],n1,reps,seed=331 if track=='demo' else 1011)
            b,mb=eng.sampling(df[col],n2,reps,seed=991 if track=='demo' else 2011)
            metrics={'small_simulated_SE':ma['simulated_se'],'large_simulated_SE':mb['simulated_se'],'small_n':n1,'large_n':n2}
            explain('standard error','It is the spread of sample means, not the spread of individual observations.')
            result_value(f'Simulated standard error, n={n1}',ma['simulated_se'])
            result_value(f'Simulated standard error, n={n2}',mb['simulated_se'])
            fig,ax=create_plot('Sample mean','Frequency');ax.hist(a,bins=25,alpha=.45,label=f'n={n1}');ax.hist(b,bins=25,alpha=.45,label=f'n={n2}');ax.legend();ax.set_title('Repeated sample means with replacement')
            summary=f'For {reps} repeated samples, estimated standard error changed from {fmt(ma["simulated_se"])} at n={n1} to {fmt(mb["simulated_se"])} at n={n2}. Larger samples usually produce less-variable averages.'
            chart=plot_and_download(fig,week,track,'Sampling distributions')
        elif week==9:
            col=pick_numeric(df,'Numerical measurement',key+'col','exam_score')
            if col is None:return
            confidence=st.selectbox('Confidence level',[.90,.95,.99],index=1,key=key+'conf',format_func=lambda x:f'{x:.0%}')
            reps=st.slider('Bootstrap resamples',300,2000,1000,step=100,key=key+'boots')
            boot,metrics=eng.confidence_interval(df[col],confidence,reps,seed=331 if track=='demo' else 2027)
            st.latex(r'\bar{x}\pm t^*_{n-1}\frac{s}{\sqrt n}')
            st.caption('x̄ = sample mean; s = sample standard deviation; n = sample size; t* = critical value for the selected confidence level.')
            result_value('Estimated sample mean',metrics['mean'])
            st.write(f'**t-based confidence interval:** {fmt(metrics["t_low"])} to {fmt(metrics["t_high"])}')
            st.write(f'**Bootstrap percentile interval:** {fmt(metrics["bootstrap_low"])} to {fmt(metrics["bootstrap_high"])}')
            explain('confidence interval')
            fig,ax=create_plot('Bootstrap sample mean','Number of resamples');ax.hist(boot,bins=26,edgecolor='white');ax.axvline(metrics['bootstrap_low'],linestyle='--',label='Lower bootstrap bound');ax.axvline(metrics['bootstrap_high'],linestyle='--',label='Upper bootstrap bound');ax.legend()
            summary=f'The estimated population mean is {fmt(metrics["mean"])}. A {confidence:.0%} t-interval spans {fmt(metrics["t_low"])} to {fmt(metrics["t_high"])}. The bootstrap interval spans {fmt(metrics["bootstrap_low"])} to {fmt(metrics["bootstrap_high"])}.'
            chart=plot_and_download(fig,week,track,'Confidence intervals')
            st.caption('Correct meaning: in repeated independent sampling, the chosen method aims to include the true population mean in the stated proportion of intervals. Biased or dependent samples may invalidate that property.')
        elif week==10:
            col=pick_numeric(df,'Measured variable',key+'col','exam_score')
            if col is None:return
            reference=st.number_input('Claimed population mean (μ₀)',value=70.0 if track=='demo' else 75.0,step=1.0,key=key+'ref')
            alternative=st.selectbox('Alternative hypothesis',['two-sided','greater','less'],key=key+'alt',format_func=lambda s:{'two-sided':'Different from claimed mean (two-sided)','greater':'Greater than claimed mean','less':'Less than claimed mean'}[s])
            use_z=st.checkbox('Population standard deviation is known (use z-test)',value=False,key=key+'isz')
            sd=st.number_input('Known population SD',min_value=.01,value=10.0,key=key+'sd') if use_z else None
            metrics=eng.one_sample(df[col],reference,alternative,sd)
            st.latex(r't=\frac{\bar{x}-\mu_0}{s/\sqrt{n}}' if not use_z else r'z=\frac{\bar{x}-\mu_0}{\sigma/\sqrt{n}}')
            st.caption('μ₀ = claimed mean; x̄ = observed sample mean; n = sample size; s = sample SD (t-test); σ = known population SD (z-test).')
            result_value('Test statistic',metrics['test_statistic'])
            result_value('p-value',metrics['p'],'Probability of a result at least this extreme if the null and assumptions are true.',5)
            result_value('Degrees of freedom',metrics['df'],'n−1 for a one-sample t-test; not needed for a z-test.')
            summary=(f'At the 5% significance level, {"reject" if metrics["reject"] else "fail to reject"} the null hypothesis that the population mean equals {fmt(reference)}. The p-value is {fmt(metrics["p"],5)}. This does not by itself establish practical importance or causation.')
            fig,ax=create_plot(nice(col),'Frequency');ax.hist(eng.numeric(df,col),bins=16,edgecolor='white');ax.axvline(reference,linestyle='--',label='Claimed mean');ax.axvline(metrics['mean'],label='Observed sample mean');ax.legend()
            chart=plot_and_download(fig,week,track,'One sample test')
        elif week==11:
            method=st.radio('Which design are you analyzing?',['Paired: same people before and after','Independent: compare two different groups'],key=key+'method')
            if method.startswith('Paired'):
                before=pick_numeric(df,'Before measurement',key+'before','before_score')
                after_opts=[c for c in numeric_cols(df) if c!=before]
                after=st.selectbox('After measurement',after_opts,index=after_opts.index('after_score') if 'after_score' in after_opts else 0,key=key+'after')
                metrics,diffs=eng.paired(df[before],df[after]);summary=(f'The estimated mean change (after minus before) is {fmt(metrics["mean_difference_after_minus_before"])}. The paired t-test p-value is {fmt(metrics["p"],5)}. At 0.05, {"reject" if metrics["reject"] else "fail to reject"} a zero average change.')
                st.latex(r't=\frac{\bar d}{s_d/\sqrt{n}}')
                st.caption('d̄ = mean paired difference; s_d = sample SD of differences; n = number of complete pairs; degrees of freedom = n−1.')
                fig,ax=create_plot('After minus before','Number of students');ax.hist(diffs,bins=12,edgecolor='white');ax.axvline(0,linestyle='--',label='No change');ax.legend()
            else:
                available_groups=[c for c in group_cols(df) if df[c].nunique(dropna=True)>=2]
                if not available_groups:st.error('Choose a dataset with two or more groups.');return
                gc=st.selectbox('Grouping variable',available_groups,format_func=nice,key=key+'grp')
                gvals=df[gc].dropna().unique().tolist()
                if len(gvals)<2:st.error('Need at least two groups.');return
                g1=st.selectbox('First group',gvals,key=key+'g1');g2=st.selectbox('Second group',[g for g in gvals if g!=g1],key=key+'g2')
                value=pick_numeric(df,'Measurement',key+'val','before_score')
                metrics=eng.independent(df.loc[df[gc]==g1,value],df.loc[df[gc]==g2,value]);summary=(f'The sample mean difference ({g1} minus {g2}) is {fmt(metrics["difference_mean1_minus_mean2"])}. Welch test p={fmt(metrics["p"],5)}. At 0.05, {"reject" if metrics["reject"] else "fail to reject"} the claim of equal population means.')
                st.caption('Welch degrees of freedom depend on the two sample sizes and observed variances; they may be non-integers.')
                fig,ax=create_plot('Groups','Observed mean');ax.bar([str(g1),str(g2)],[metrics['mean1'],metrics['mean2']])
            result_value('Test statistic',metrics['t'])
            result_value('p-value',metrics['p'],'Calculated using the t-distribution and the matching degrees of freedom.',5)
            result_value('Degrees of freedom',metrics['df'])
            chart=plot_and_download(fig,week,track,'Two sample and paired tests')
        elif week==12:
            x=pick_numeric(df,'X-axis numerical variable',key+'x','sepal_length_cm' if track=='demo' else 'alcohol')
            ys=[c for c in numeric_cols(df) if c!=x]
            y=st.selectbox('Y-axis numerical variable',ys,format_func=nice,index=ys.index('petal_length_cm' if track=='demo' else 'color_intensity') if ('petal_length_cm' if track=='demo' else 'color_intensity') in ys else 0,key=key+'y')
            data,metrics=eng.pearson(df,x,y)
            result_value('Pearson correlation r',metrics['Pearson r'],'Between −1 and +1. Its sign indicates direction; magnitude describes the linear association.')
            result_value('p-value',metrics['p'],'Tests zero population linear correlation under model assumptions.',5)
            fig,ax=create_plot(nice(x),nice(y));ax.scatter(data[x],data[y],s=18,alpha=.5);ax.set_title(f'{nice(y)} versus {nice(x)}')
            summary=f'The sample correlation between {nice(x)} and {nice(y)} is r={fmt(metrics["Pearson r"])}. This is an association in the observed dataset, not evidence by itself of cause and effect.'
            chart=plot_and_download(fig,week,track,'Correlation')
        elif week==13:
            y=pick_numeric(df,'Response (what you want to explain)',key+'y','bike_trips')
            opts=[c for c in numeric_cols(df) if c!=y]
            preferred=['temperature_c','wind_kmh','rain'];initial=[x for x in preferred if x in opts]
            predictors=st.multiselect('Predictor(s): choose 1 for simple, 2 or more for multiple regression',opts,format_func=nice,default=initial[:2] if len(initial)>=2 else opts[:1],key=key+'xs')
            if not predictors:st.info('Select at least one predictor.');return
            d,model,coef,metrics=eng.regression(df,y,predictors)
            st.latex(r'\hat y=b_0+b_1x' if len(predictors)==1 else r'\hat y=b_0+b_1x_1+\cdots+b_kx_k')
            st.caption('ŷ = fitted response; b₀ = intercept; b₁, etc. = estimated change per unit of predictor when others are held constant.')
            st.dataframe(shown_df(coef.round(5)),hide_index=True,use_container_width=True)
            explain('residual','Observed value minus the model’s predicted value.')
            result_value('R-squared',metrics['R-squared'],'Fraction of variation explained in this dataset; not a measure of causation.')
            result_value('Root mean squared error',metrics['RMSE'],'Typical scale of squared prediction errors, in response units.')
            fig,ax=create_plot('Predicted value','Residual (observed minus predicted)');ax.scatter(model.fittedvalues,model.resid,s=18,alpha=.5);ax.axhline(0,linestyle='--');ax.set_title('Check residuals for patterns')
            details=coef
            chart=plot_and_download(fig,week,track,'Regression diagnostics',details)
            st.markdown('#### Actual versus predicted results')
            fig2,ax2=create_plot('Observed response','Predicted response')
            ax2.scatter(d[y],model.fittedvalues,alpha=.6,s=20)
            lo=min(d[y].min(),model.fittedvalues.min());hi=max(d[y].max(),model.fittedvalues.max())
            ax2.plot([lo,hi],[lo,hi],linestyle='--',label='Perfect prediction');ax2.legend()
            plot_and_download(fig2,week,track,'Actual versus predicted')
            st.caption('Points near the dashed diagonal represent better in-sample agreement. A good fit on these observations does not guarantee accurate predictions on new data.')
            summary=f'Regression of {nice(y)} using {", ".join(map(nice,predictors))} has R²={fmt(metrics["R-squared"])} and RMSE={fmt(metrics["RMSE"])}. Interpret slopes in the units of each variable, and inspect residuals before trusting the model.'
        elif week==14:
            method=quality_part
            if method.startswith('Part A'):
                gcol='species' if track=='demo' else 'cultivar'
                groups=[c for c in group_cols(df) if df[c].nunique(dropna=True)>=3]
                if gcol not in groups:gcol=groups[0] if groups else None
                if gcol is None:st.error('Need three categorical groups.');return
                group=st.selectbox('Group variable',groups,index=groups.index(gcol),format_func=nice,key=key+'group')
                col=pick_numeric(df,'Numerical measurement',key+'num','petal_length_cm' if track=='demo' else 'alcohol')
                if col is None:return
                d,details,metrics=eng.anova(df,col,group)
                st.latex(r'F=\frac{MS_{\mathrm{between}}}{MS_{\mathrm{within}}}')
                st.caption('MS between = variation of group means; MS within = variation inside groups. Degrees of freedom: groups−1 and observations−groups.')
                st.dataframe(shown_df(details.round(3)),hide_index=True,use_container_width=True)
                result_value('F statistic',metrics['F'])
                result_value('p-value',metrics['p'],'Evidence against the claim that all population group means are equal.',6)
                fig,ax=create_plot(nice(group),'Sample mean');ax.bar(details[group].astype(str),details['mean']);ax.tick_params(axis='x',labelrotation=12)
                summary=f'For {metrics["groups"]} groups, ANOVA F={fmt(metrics["F"])} and p={fmt(metrics["p"],6)}. At 0.05, {"there is evidence at least one population mean differs" if metrics["p"]<.05 else "there is insufficient evidence of unequal population means"}. ANOVA alone does not identify which pairs differ.'
                chart=plot_and_download(fig,week,track,'ANOVA comparison',details)
            else:
                fac=df
                st.caption('Simulated manufacturing measurements. The two example series are separate so group work does not repeat the classroom results.')
                st.dataframe(shown_df(fac.head(7)),hide_index=True)
                baseline=st.slider('Number of initial baseline measurements',10,35,25,key=key+'baseline')
                metrics=eng.control_limits(fac.diameter_mm,baseline)
                explain('control limits','Limits use first n baseline observations, centered on the baseline average with ±3 baseline sample SD. Classroom illustration, not a formal individuals/moving-range chart.')
                result_value('Upper limit',metrics['UCL'])
                result_value('Lower limit',metrics['LCL'])
                result_value('Points outside limits',metrics['outside_count'])
                fig,ax=create_plot('Measurement order','Diameter (mm)');ax.plot(fac.sample_number,fac.diameter_mm,marker='o',markersize=3,linewidth=1);ax.axhline(metrics['center'],label='Baseline mean');ax.axhline(metrics['UCL'],linestyle='--',label='Upper limit');ax.axhline(metrics['LCL'],linestyle='--',label='Lower limit');ax.axvline(baseline+.5,linestyle=':',label='End of baseline');ax.legend(fontsize=8)
                summary=f'Using the first {baseline} measurements as a baseline, the illustrative limits are {fmt(metrics["LCL"])} to {fmt(metrics["UCL"])} mm. {metrics["outside_count"]} point(s) lie outside. These suggest potential changes that merit investigation, not automatic defective products.'
                chart=plot_and_download(fig,week,track,'Control chart')
        else:return
    except (ValueError, KeyError, IndexError, ZeroDivisionError) as exc:
        st.error('Unable to calculate these results: '+str(exc))
        st.info('Try a different column or group, or use the built-in dataset for this week.')
        return
    if summary:
        if track=='demo':
            interpret_box(summary,'Statistical calculations assume suitable sampling and data conditions; association does not automatically mean causation.')
        else:
            st.info('**Student interpretation:** The app has calculated the statistics and shown the figure. Write what your results mean in My Notebook. A ready-made interpretation is intentionally not shown.')
        make_record(week,track,ds,metrics,summary if track=='demo' else '',chart,method=method)
    if df is not None and track!='student' and week in (1,2,12,13):
        with st.expander('Extra solved questions and class practice',expanded=False):
            data_practice(week,track,df,key)
    if df is not None and week not in (1,2,14):
        with st.expander('Explore more: other variables and graphs (optional)',expanded=False):
            interactive_chart(df,key+'_optional')
    if track=='student':
        st.markdown('#### Group take-home assignment')
        st.write(WEEKS[week]['task'])
        st.caption('Choose your instructor-assigned built-in dataset and variables. Explain your statistics, include a relevant figure, and identify one limitation. Only scheduled groups present formally on Friday.')


def notebook_page(week):
    if week in (8,15):
        st.info('This is a revision week. Use Wrap-Up or Exam Practice instead of a new assignment.')
        return
    st.subheader('My Notebook: Group Take-Home Assignment')
    st.write('**Group take-home task:** '+WEEKS[week]['task'])
    st.caption('Your answers stay in this browser session until you download them. This app does not submit work to Canvas or store it on a server.')
    with st.expander('Continue an earlier notebook from a JSON backup'):
        prior=st.file_uploader('Choose a backup created by this app',type=['json'],key=f'backup_upload_{week}')
        if prior is not None and st.button('Restore my written responses',key=f'backup_restore_{week}'):
            try:
                obj=json.load(prior)
                if int(obj.get('week',-1))!=week or not isinstance(obj.get('student_notes'),dict):
                    st.error('This backup belongs to another week or is not a valid MATH 331 notebook.')
                else:
                    st.session_state['student_name']=str(obj.get('student',''))[:200]
                    st.session_state['student_group']=str(obj.get('group',''))[:100]
                    for field in ['question','variables','evidence','interpretation','limitation','next']:
                        st.session_state[f'notes_{week}_{field}']=str(obj['student_notes'].get(field,''))[:10000]
                    st.success('Written notebook notes restored. Rerun your analysis if you also need its chart.')
                    st.rerun()
            except (ValueError,TypeError,KeyError,json.JSONDecodeError) as exc:
                st.error('Could not restore this backup: '+str(exc))
    st.text_input('Your name or initials (optional)',key='student_name')
    st.text_input('Group (optional)',key='student_group',placeholder='Group A')
    saved=st.session_state.get(f'record_{week}_student')
    if saved:
        st.success('Your analysis is ready: '+saved['dataset'])
        if saved.get('interpretation') and saved['track']=='demo':st.write(saved['interpretation'])
    else:st.warning('First complete My Assignment for this week, then return here to record findings.')
    fields=[('question','My own statistical question'),('variables','Variables and method I used'),('evidence','The main numerical result and figure'),('interpretation','What the result means in simple English'),('limitation','One assumption or limitation'),('next','What I would examine next')]
    for fid,label in fields:
        st.text_area(label,key=f'notes_{week}_{fid}',height=75)
    st.markdown('**For scheduled Friday presenters:** Three short slides: (1) question and data, (2) method and chart, (3) findings and limitations.')
    note={fid:st.session_state.get(f'notes_{week}_{fid}','') for fid,_ in fields}
    info={'week':week,'title':WEEKS[week]['title'],'student':st.session_state.get('student_name',''),'group':st.session_state.get('student_group',''),
          'assignment_dataset':saved['dataset'] if saved else '', 'method':saved['method'] if saved else '',
          'auto_calculated_metrics':saved['metrics'] if saved else {},
          'student_notes':note}
    report=[f'# MATH 331: Week {week} Assignment Notebook',f'**Topic:** {WEEKS[week]["title"]}',f'**Student:** {info["student"]}',f'**Group:** {info["group"]}',
            f'**Dataset:** {info["assignment_dataset"]}',f'**Statistical method:** {info["method"]}','\n## Auto-calculated statistical values']
    report.extend(f'- **{k}:** {v}' for k,v in info['auto_calculated_metrics'].items())
    for fid,label in fields:report.extend([f'\n## {label}',note[fid] or '[Not completed]'])
    report.extend(['\n## Suggested 3-slide Friday presentation','1. Statistical question and dataset','2. Main calculation/figure','3. Interpretation and limitation','\n*This notebook is not submitted automatically. Upload your own work to Canvas.*'])
    st.download_button('⬇ Download my notebook (.md)','\n\n'.join(report).encode('utf-8'),file_name=f'MATH331_Week{week}_Notebook.md',mime='text/markdown')
    backup={k:v for k,v in info.items()}
    st.download_button('⬇ Download editable JSON backup',json.dumps(backup,indent=2).encode('utf-8'),file_name=f'MATH331_Week{week}_Backup.json',mime='application/json')
    if saved and saved.get('chart_png'):
        st.download_button('⬇ Download my assignment chart',saved['chart_png'],file_name=f'MATH331_Week{week}_Assignment.png',mime='image/png')


def quiz_page(week,mode='wrap'):
    questions=bank_for_week(week)
    prefix=f'quiz_{mode}_{week}'
    idx_key=prefix+'_idx';score_key=prefix+'_score';result_key=prefix+'_answers'
    if idx_key not in st.session_state:
        st.session_state[idx_key]=0;st.session_state[score_key]=0;st.session_state[result_key]={}
    idx=st.session_state[idx_key];responses=st.session_state[result_key]
    st.write(f'**{len(questions)} explained questions** • Answer one at a time. These are for practice, not a Canvas quiz.')
    st.progress(min((idx+1)/len(questions),1.0))
    if idx>=len(questions):
        st.success(f'Practice completed: {st.session_state[score_key]}/{len(questions)} correct.')
        report=[f'MATH 331 practice: Week {week}',f'Score: {st.session_state[score_key]}/{len(questions)}','']
        for q in questions:
            r=responses.get(q['id'],{})
            report.append(f"{q['question']}\nYour answer: {r.get('chosen','Not answered')}\nCorrect: {q['options'][q['correct']]}\nExplanation: {q['explanation']}\n")
        st.download_button('Download explained answers','\n'.join(report).encode('utf-8'),file_name=f'MATH331_Week{week}_Practice.txt',mime='text/plain')
        if st.button('Try the questions again',key=prefix+'_reset'):
            st.session_state[idx_key]=0;st.session_state[score_key]=0;st.session_state[result_key]={};st.rerun()
        return
    q=questions[idx]
    st.markdown(f'#### Question {idx+1} of {len(questions)}')
    st.write(q['question'])
    selected=st.radio('Choose one answer',q['options'],index=None,key=prefix+f'_choice_{idx}')
    if q['id'] not in responses:
        if st.button('Check my answer',disabled=selected is None,key=prefix+'_check'):
            right=(selected==q['options'][q['correct']]);responses[q['id']]={'chosen':selected,'right':right}
            st.session_state[score_key]+=int(right);st.rerun()
    else:
        ok=responses[q['id']]['right']
        (st.success if ok else st.error)('Correct!' if ok else 'Not quite. The correct answer is: '+q['options'][q['correct']])
        st.info('**Explanation:** '+q['explanation'])
        if st.button('Next question →',key=prefix+'_next'):
            st.session_state[idx_key]+=1;st.rerun()
    st.caption(f'Score so far: {st.session_state[score_key]} correct')


def terms_page(week):
    st.subheader('Learning Library: Simple Statistics Dictionary')
    q=st.text_input('Search a word or concept',placeholder='Example: p-value, sample, standard error')
    keys=[k for k in sorted(GLOSSARY) if q.lower() in k.lower() or q.lower() in GLOSSARY[k].lower()]
    if not keys:st.info('No match. Try a simpler term.');return
    selected=st.selectbox('Select one term to understand',keys,index=keys.index(WEEKS[week]['terms'][0]) if WEEKS[week]['terms'][0] in keys else 0)
    st.markdown(f'### {selected.title()}')
    st.write(GLOSSARY[selected])
    st.caption('All formulas are explained in the weekly lessons when they appear.')
    st.markdown('**Terms for this week**')
    for term in WEEKS[week]['terms']:explain(term)


LEARNING_OUTCOMES={
1:['Explain what the observations (rows) and variables (columns) in a dataset represent.', 'Distinguish categories from numerical measurements and summarize a numerical variable.', 'Choose bar charts or pie charts for categories, histograms for numerical distributions, and boxplots or average bar charts to compare numerical measurements across categories.'],
2:['Calculate and explain mean, median, mode, range, sample variance, and standard deviation.', 'Select numerical variables to compare their distributions.', 'Describe how scores differ between categories using graphs.'],
3:['List events and calculate their joint, conditional and union probabilities.', 'Read a two-way frequency table and identify the correct denominator.', 'Compare theoretical and cumulative experimental probability over many trials.'],
4:['Identify a prior belief and the new evidence used to update it.', 'Name the prior, likelihood, and probability of evidence in Bayes’ formula.', 'Calculate a posterior probability and explain what changed and why.'],
5:['Solve exact, at-least and at-most binomial probability questions.', 'Solve Poisson event-count problems for a defined time interval.', 'Compare when to use binomial versus Poisson, including their assumptions, parameters and formulas.'],
6:['Identify when an approximately bell-shaped measurement can be described by a normal distribution and calculate its z-score and probability.', 'Use exponential models only for appropriate time-to-next-event questions.', 'Interpret shaded probability areas and both axes.'],
7:['Explain how individual measurements differ from averages calculated from many separate random samples.', 'Estimate standard error by simulation.', 'Explain the effect of sample size and the central limit theorem.'],
8:['Review descriptive statistics, probability, distributions, and sampling.', 'Choose the correct formula for a question.', 'Explain results clearly in preparation for the midterm.'],
9:['Distinguish an estimate from a population parameter.', 'Calculate and interpret a t-based confidence interval.', 'Compare a confidence interval with a bootstrap interval.'],
10:['State null and alternative hypotheses.', 'Choose a one-sample t-test or an appropriately justified z-test.', 'Interpret the test statistic, p-value, and decision.'],
11:['Decide whether a study uses paired or independent observations.', 'Calculate and interpret matched-pair or Welch t-test results.', 'Explain the difference between statistical evidence and practical importance.'],
12:['Choose two numerical variables and draw a scatterplot with a fitted straight line.', 'Calculate and compare Pearson, Spearman and Kendall correlations.', 'Interpret association and explain why it does not establish cause and effect.'],
13:['Identify the response and predictor variables.', 'Fit and interpret simple and multiple regression models.', 'Read regression coefficients, residuals, and model-fit measures.'],
14:['Compare three or more group means using ANOVA.', 'Interpret an F statistic and p-value.', 'Understand basic control charts and why unusual process points warrant investigation.'],
15:['Select suitable descriptive or inferential methods for new examples.', 'Explain graphs and calculations in everyday language.', 'Identify topics needing revision before the final examination.'],
}

validate_guidance(LEARNING_OUTCOMES)


def week_motivation(week, compact=False):
    info=MOTIVATION[week]
    if compact:
        st.caption(info['reason'])
    else:
        st.markdown('### Motivation for Today’s Class')
        st.write(info['reason'])
        st.write('**Where it helps:** ' + info['use'])
        with st.expander('What to remember',expanded=True):
            st.write(info['caution'])


def learned_page(week):
    st.subheader('What We Learned Today')
    st.caption('The main ideas to remember from this lab.')
    for idx,(outcome,answer) in enumerate(zip(LEARNING_OUTCOMES[week],CONCLUSIONS[week]),1):
        with st.expander(f'{idx}. {outcome}',expanded=idx==1):
            st.write(answer)
    st.caption('Use Wrap-Up to test your understanding.')


def today(week):
    info=WEEKS[week]
    st.subheader('Today’s Class')
    motivation_tab,outcomes_tab,plan_tab=st.tabs(['Motivation','Learning Outcomes','Weekly Activities'])
    with motivation_tab:
        week_motivation(week)
    with outcomes_tab:
        st.markdown('### By the end of this lab, you should be able to:')
        for idx,goal in enumerate(LEARNING_OUTCOMES[week],1):
            st.write(f'**{idx}.** {goal}')
        with st.expander('Key terms and mathematical symbols',expanded=False):
            for term in info['terms']:explain(term)
        if info['formulas']:
            with st.expander('Key formulas for this topic',expanded=False):
                for formula in info['formulas']:st.latex(formula)
                st.caption('Each formula is worked through in the statistical lab. The symbols are explained beside the calculation.')
    with plan_tab:
        if week in (8,15):
            st.markdown('**Revision:** Practice the course problems and review earlier conclusions.')
        else:
            st.markdown('**Wednesday Lab:** '+info['aim'])
            st.markdown('**Group Assignment:** '+RESEARCH_QUESTIONS.get(week,info['task']))



def short_optional_practice(week):
    """At most three concise review questions; no repeated dataset or long worked examples."""
    questions=bank_for_week(week)[:3]
    st.caption('Three short questions to reinforce this week’s guided lab. These are optional.')
    for i,item in enumerate(questions,1):
        st.markdown(f'**Question {i}: {item["question"]}**')
        chosen=st.radio('Choose your answer',item['options'],key=f'quick_answer_{week}_{i}',
                        index=None,label_visibility='collapsed')
        if st.button(f'Check answer {i}',key=f'quick_check_{week}_{i}'):
            if chosen is None:
                st.info('Choose an answer first.')
            elif item['options'].index(chosen)==item['correct']:
                st.success('Correct. '+item['explanation'])
            else:
                st.info('Review: '+item['explanation'])


# Each week keeps the original academic opening. Only Wednesday calculations
# require sequential completion; group research must be reachable immediately.
st.sidebar.title('MTH 331')
st.sidebar.caption('Applied Probability and Statistics · Morgan State University')
week=st.sidebar.selectbox('Instructional week',list(WEEKS),format_func=lambda w:f'Week {w}: {WEEKS[w]["title"][:42]}')
if st.session_state.get('_previous_week') != week:
    st.session_state['_previous_week']=week
    st.session_state['_stage_week']=0
    st.session_state['_page_week']='Today’s Class'
    st.session_state[f'guided_done_{week}_class']=False
    st.session_state.pop(f'guided_step_{week}_class',None)
    st.session_state.pop(f'guided_reveal_{week}_class',None)
    st.session_state.pop(f'guided_data_commit_{week}_class',None)
    st.session_state.pop(f'guided_data_started_{week}_class',None)

class_path=['Today’s Class','Wednesday Lab','What We Learned Today','Wrap-Up']
completed=max(0,min(st.session_state.setdefault('_stage_week',0),len(class_path)-1))
with st.sidebar:
    st.markdown('**Weekly progress**')
    st.progress(completed/(len(class_path)-1))
    st.caption('Reopen any completed section. New Wednesday steps are unlocked as you finish them.')
    for i,page in enumerate(class_path):
        # All unlocked sections are clickable, even while reviewing Wrap-Up.
        accessible=i<=completed
        mark='✓ ' if i<completed else '→ ' if i==completed else '🔒 '
        if st.button(mark+page,key=f'visit_{week}_{i}',disabled=not accessible,
                     use_container_width=True):
            st.session_state[f'extra_{week}']='Class sequence'
            st.session_state['_page_week']=page
            st.rerun()
    st.divider()
    # Friday assignments are NOT gated by Wednesday or Wrap-Up completion.
    if week not in (8,15):
        if st.button('Group Assignment · Open anytime',key=f'visit_group_{week}',
                     use_container_width=True):
            st.session_state[f'extra_{week}']='Class sequence'
            st.session_state['_page_week']='Group Assignment'
            st.rerun()
    st.divider()
    extra=st.selectbox('Independent study (always available)',
                       ['Class sequence','Learning Library','Exam Practice'],key=f'extra_{week}')

current=st.session_state.get('_page_week','Today’s Class')
if current not in class_path+['Group Assignment']:
    current='Today’s Class'
if current in class_path and class_path.index(current)>completed:
    current=class_path[completed]
nav=current if extra=='Class sequence' else extra
st.title('MTH 331 · Applied Statistics Lab Studio')
st.markdown(f'### Week {week}: {WEEKS[week]["title"]}')
if week in (8,15):st.info('Revision week: use the practice and learning library. The weekly sequence is available for review.')
if nav=='Learning Library':
    terms_page(week)
elif nav=='Today’s Class':
    today(week)
elif nav=='Wednesday Lab':
    st.subheader('Wednesday Lab')
    guided_lab(week,'class')
    if week not in (8,15):
        with st.expander('Optional class practice · 3 quick questions',expanded=False):
            short_optional_practice(week)
elif nav=='What We Learned Today':learned_page(week)
elif nav=='Wrap-Up':
    st.subheader('Wrap-Up · Check Your Understanding')
    quiz_page(week)
elif nav=='Group Assignment':
    st.subheader('Group Assignment')
    if week in (8,15):st.info('Revision week: practice and review earlier group results.')
    else:group_page(week)
elif nav=='Exam Practice':
    st.subheader('Exam Practice')
    target=st.selectbox('Practice for',[(8,'Midterm: Weeks 1–7'),(15,'Final: Weeks 9–14')],format_func=lambda p:p[1])
    quiz_page(target[0],mode='exam')

if nav in class_path:
    index=class_path.index(nav)
    if index<len(class_path)-1:
        st.divider()
        required_lab=(nav=='Wednesday Lab' and week not in (8,15))
        lab_done=st.session_state.get(f'guided_done_{week}_class',False)
        if required_lab and not lab_done:
            st.info('Finish the guided Wednesday calculations to unlock What We Learned Today. You can open Group Assignment at any time from the sidebar.')
        next_title=class_path[index+1]
        unlocking=index==completed
        label=(f'Complete and continue to {next_title} →' if unlocking else f'Go to {next_title} →')
        if st.button(label,type='primary',disabled=required_lab and not lab_done,
                     key=f'continue_{week}_{index}'):
            if unlocking:
                st.session_state['_stage_week']=min(completed+1,len(class_path)-1)
            st.session_state['_page_week']=next_title
            st.rerun()
    else:
        st.divider()
        if st.button('Open Group Assignment →',key=f'from_wrap_to_group_{week}'):
            st.session_state['_page_week']='Group Assignment'
            st.rerun()
if nav in class_path+['Group Assignment']:
    st.caption('Completed sections stay available from the sidebar; only a newly confirmed dataset restarts its guided calculations.')
st.divider()
st.caption('This app was created by Chibuike C. Ibebuchi, PhD · © 2027')
