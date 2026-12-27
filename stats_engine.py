"""Statistical calculations separate from Streamlit for verification and teaching clarity."""
import math
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm


def numeric(frame, col):
    series=pd.to_numeric(frame[col],errors='coerce').dropna()
    if len(series)<2: raise ValueError('Select a numerical column with at least two valid values.')
    return series


def descriptive(series):
    s=pd.Series(series).dropna().astype(float)
    if len(s)<2: raise ValueError('At least two numerical observations are required.')
    modes=s.mode()
    return {'n':len(s),'mean':float(s.mean()),'median':float(s.median()),'mode':float(modes.iloc[0]) if not modes.empty else float('nan'),
            'minimum':float(s.min()),'maximum':float(s.max()),'range':float(s.max()-s.min()),
            'sample_variance':float(s.var(ddof=1)),'sample_sd':float(s.std(ddof=1)),'q1':float(s.quantile(.25)),'q3':float(s.quantile(.75))}


def conditional(frame,a_col,a_val,b_col,b_val):
    subset=frame[[a_col,b_col]].dropna()
    if subset.empty: raise ValueError('No complete observations for the selected events.')
    a=(subset[a_col]==a_val); b=(subset[b_col]==b_val)
    pa=float(a.mean());pb=float(b.mean());pab=float((a&b).mean())
    if pa==0 or pb==0: raise ValueError('The selected event has zero frequency. Select a different event.')
    return {'n':len(subset),'P(A)':pa,'P(B)':pb,'P(A and B)':pab,'P(A given B)':pab/pb,'P(B given A)':pab/pa,
            'Bayes result':(pab/pb)*pb/pa, 'independence_gap':pab-pa*pb}


def discrete(n,p,k,lam,k_poisson):
    if not(0<=k<=n) or not 0<=p<=1 or lam<=0 or k_poisson<0: raise ValueError('Check the distribution parameters.')
    return {'binomial_exact':float(stats.binom.pmf(k,n,p)), 'binomial_mean':float(n*p),'poisson_exact':float(stats.poisson.pmf(k_poisson,lam)), 'poisson_mean':float(lam)}


def continuous(mu,sigma,x,rate,t):
    if sigma<=0 or rate<=0 or t<0:raise ValueError('The standard deviation and rate must be positive, and waiting time cannot be negative.')
    return {'z':(x-mu)/sigma,'P(X<=x)':float(stats.norm.cdf(x,loc=mu,scale=sigma)),
            'P(wait<=t)':float(stats.expon.cdf(t,scale=1/rate)),'average_wait':1/rate}


def sampling(series,n,repetitions,seed=331):
    x=pd.Series(series).dropna().to_numpy(dtype=float)
    if len(x)<2: raise ValueError('Use at least two values.')
    rng=np.random.default_rng(seed)
    means=rng.choice(x,size=(repetitions,n),replace=True).mean(axis=1)
    return means,{'dataset_mean':float(x.mean()),'average_sample_mean':float(means.mean()),'simulated_se':float(means.std(ddof=1)),
                  'expected_se_from_empirical_distribution':float(x.std(ddof=0)/math.sqrt(n))}


def confidence_interval(series,confidence=.95,rep=1200,seed=331):
    x=pd.Series(series).dropna().to_numpy(dtype=float)
    n=len(x)
    if n<3:raise ValueError('Use at least three observations.')
    mean=float(x.mean());s=float(x.std(ddof=1));sem=s/math.sqrt(n)
    critical=stats.t.ppf((1+confidence)/2,df=n-1)
    low,high=mean-critical*sem,mean+critical*sem
    rng=np.random.default_rng(seed)
    boot=rng.choice(x,size=(rep,n),replace=True).mean(axis=1)
    blo,bhi=np.quantile(boot,[(1-confidence)/2,(1+confidence)/2])
    return boot, {'n':n,'mean':mean,'sample_sd':s,'standard_error':sem,'degrees_freedom':n-1,
                  't_critical':float(critical),'t_low':float(low),'t_high':float(high),
                  'bootstrap_low':float(blo),'bootstrap_high':float(bhi)}


def one_sample(series,reference=70,alternative='two-sided',known_sigma=None,alpha=.05):
    x=pd.Series(series).dropna().to_numpy(dtype=float)
    if len(x)<3:raise ValueError('At least three values are needed.')
    n=len(x); mean=float(x.mean());s=float(x.std(ddof=1));
    if known_sigma is not None:
        if known_sigma<=0:raise ValueError('The known standard deviation must be positive.')
        se=known_sigma/math.sqrt(n);stat=(mean-reference)/se if se>0 else float('nan')
        dist=stats.norm;df=None;kind='z-test (known population SD)'
    else:
        se=s/math.sqrt(n)
        if se<=0: raise ValueError('All observations are identical; this standard-error test is not valid.')
        stat=(mean-reference)/se; df=n-1;dist=stats.t(df=df);kind='one-sample t-test'
    if alternative=='two-sided':p=float(2*dist.sf(abs(stat)))
    elif alternative=='greater':p=float(dist.sf(stat))
    else:p=float(dist.cdf(stat))
    return {'test':kind,'n':n,'mean':mean,'reference':reference,'standard_error':se,
            'test_statistic':float(stat),'df':df,'p':p,'reject':p<alpha,'alpha':alpha}


def paired(before,after,alpha=.05):
    pair=pd.DataFrame({'before':pd.to_numeric(pd.Series(before),errors='coerce'),
                       'after':pd.to_numeric(pd.Series(after),errors='coerce')}).dropna()
    if len(pair)<3:raise ValueError('At least three complete before-and-after pairs are needed.')
    difference=pair.after-pair.before
    if difference.std(ddof=1)==0: raise ValueError('Paired differences have no variation; this t-test is undefined.')
    result=stats.ttest_rel(pair.after,pair.before)
    return {'test':'paired t-test','n_pairs':len(pair),'mean_difference_after_minus_before':float(difference.mean()),
            'df':len(pair)-1,'t':float(result.statistic),'p':float(result.pvalue),'reject':bool(result.pvalue<alpha),'alpha':alpha},difference


def independent(a,b,alpha=.05):
    x=pd.Series(a).dropna().astype(float).to_numpy();y=pd.Series(b).dropna().astype(float).to_numpy()
    if len(x)<3 or len(y)<3:raise ValueError('At least three observations in each group are needed.')
    if x.var(ddof=1)==0 and y.var(ddof=1)==0:raise ValueError('Both groups have zero variance.')
    result=stats.ttest_ind(x,y,equal_var=False)
    v1=x.var(ddof=1)/len(x);v2=y.var(ddof=1)/len(y)
    df=(v1+v2)**2/(v1**2/(len(x)-1)+v2**2/(len(y)-1))
    return {'test':'Welch independent t-test','n1':len(x),'n2':len(y),'mean1':float(x.mean()),'mean2':float(y.mean()),
            'difference_mean1_minus_mean2':float(x.mean()-y.mean()),'df':float(df),'t':float(result.statistic),
            'p':float(result.pvalue),'reject':bool(result.pvalue<alpha),'alpha':alpha}


def pearson(frame,xcol,ycol):
    d=frame[[xcol,ycol]].apply(pd.to_numeric,errors='coerce').dropna()
    if len(d)<4:raise ValueError('At least four complete pairs are needed.')
    if d[xcol].nunique()<2 or d[ycol].nunique()<2: raise ValueError('Both variables must vary.')
    r,p=stats.pearsonr(d[xcol],d[ycol])
    return d,{'n':len(d),'Pearson r':float(r),'p':float(p)}


def regression(frame,ycol,xcols):
    cols=list(dict.fromkeys([ycol]+list(xcols)))
    if ycol in xcols:raise ValueError('Predictors must differ from the response.')
    data=frame[cols].apply(pd.to_numeric,errors='coerce').dropna()
    if len(data)<max(6,len(xcols)+3):raise ValueError('Too few complete rows for the selected predictors.')
    if any(data[x].nunique()<2 for x in xcols):raise ValueError('A chosen predictor has no variation.')
    X=sm.add_constant(data[xcols],has_constant='add')
    model=sm.OLS(data[ycol],X).fit()
    if model.df_resid<=0:raise ValueError('Not enough residual degrees of freedom.')
    coef=pd.DataFrame({'term':model.params.index,'coefficient':model.params.values,'p_value':model.pvalues.values})
    return data,model,coef,{'n':len(data),'R-squared':float(model.rsquared),
              'adjusted_R-squared':float(model.rsquared_adj),'RMSE':float(np.sqrt(np.mean(model.resid**2))),
              'residual_df':float(model.df_resid)}


def anova(frame,value_col,group_col):
    d=frame[[value_col,group_col]].copy()
    d[value_col]=pd.to_numeric(d[value_col],errors='coerce')
    d=d.dropna()
    groups=[grp[value_col].to_numpy(dtype=float) for _,grp in d.groupby(group_col)]
    if len(groups)<3:raise ValueError('Choose a category with three or more groups.')
    if any(len(g)<2 for g in groups):raise ValueError('Each group needs at least two observations.')
    F,p=stats.f_oneway(*groups)
    overall=float(d[value_col].mean());n=len(d);k=len(groups)
    ssb=sum(len(g)*(g.mean()-overall)**2 for g in groups)
    ssw=sum(((g-g.mean())**2).sum() for g in groups)
    dfb=k-1;dfw=n-k
    msb=ssb/dfb;msw=ssw/dfw
    desc=d.groupby(group_col)[value_col].agg(['count','mean','std']).reset_index()
    return d,desc,{'n':n,'groups':k,'F':float(F),'p':float(p),'df_between':dfb,'df_within':dfw,'SS_between':float(ssb),'SS_within':float(ssw),
                        'MS_between':float(msb),'MS_within':float(msw)}


def control_limits(series,baseline_n=25):
    s=np.asarray(pd.Series(series).dropna(),dtype=float)
    if len(s)<=baseline_n or baseline_n<5:raise ValueError('A baseline of at least five points and later observations is required.')
    baseline=s[:baseline_n]
    center=float(baseline.mean()); sd=float(baseline.std(ddof=1)); ucl=center+3*sd;lcl=center-3*sd
    outside=np.where((s>ucl)|(s<lcl))[0]+1
    return {'center':center,'baseline_sd':sd,'UCL':ucl,'LCL':lcl,'outside_count':len(outside),'outside_indices':outside.tolist(),'baseline_n':baseline_n}
