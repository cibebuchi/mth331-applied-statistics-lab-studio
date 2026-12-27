"""Pure, testable numerical routines for MATH 331 classroom problems.

All numerical probabilities are checked against SciPy distributions. Every result
contains numbers rather than unsupported prewritten statistical conclusions.
"""
from __future__ import annotations
import math
import numpy as np
from scipy import stats


def table_probabilities(n11: int,n12: int,n21: int,n22: int) -> dict:
    a=np.array([[n11,n12],[n21,n22]],dtype=float)
    if np.any(a<0) or a.sum()==0:raise ValueError('All table counts must be nonnegative, with at least one observation.')
    total=a.sum(); row1=a[0].sum();col1=a[:,0].sum()
    return {'total':int(total),'row_a':int(row1),'column_b':int(col1),
            'joint':float(a[0,0]/total),'a':float(row1/total),'b':float(col1/total),
            'a_given_b':float(a[0,0]/col1) if col1 else math.nan,
            'b_given_a':float(a[0,0]/row1) if row1 else math.nan,
            'a_or_b':float((row1+col1-a[0,0])/total),
            'independent_difference':float(a[0,0]/total-row1/total*col1/total)}


def probability_simulation(p:float,n:int,seed:int=331):
    if not 0<=p<=1 or not 1<=n<=10000:raise ValueError('Use a probability between 0 and 1 and 1 to 10,000 trials.')
    rng=np.random.default_rng(seed);out=(rng.random(n)<p).astype(int)
    curve=np.cumsum(out)/np.arange(1,n+1)
    return out,curve


def bayes(prior:float,sensitivity:float,false_positive:float) -> dict:
    if any(not 0<=v<=1 for v in (prior,sensitivity,false_positive)):
        raise ValueError('All probabilities must lie between 0 and 1.')
    true_and_positive=prior*sensitivity
    false_and_positive=(1-prior)*false_positive
    evidence=true_and_positive+false_and_positive
    return {'positive':evidence,'true_positive_joint':true_and_positive,
            'false_positive_joint':false_and_positive,'posterior':true_and_positive/evidence if evidence>0 else math.nan,
            'negative':1-evidence,'negative_posterior':prior*(1-sensitivity)/(1-evidence) if evidence<1 else math.nan}



def bayes_from_student_counts(passed_participants:int,not_passed_participants:int,passed_nonparticipants:int,not_passed_nonparticipants:int)->dict:
    """Student-friendly Bayes calculation from an editable two-by-two table.

    Question: among students who passed, what fraction participated?
    """
    counts=(passed_participants,not_passed_participants,passed_nonparticipants,not_passed_nonparticipants)
    if any(not isinstance(v,(int,np.integer)) or v<0 for v in counts):
        raise ValueError('All four entries must be nonnegative whole-number counts.')
    total=sum(counts)
    passed=passed_participants+passed_nonparticipants
    participated=passed_participants+not_passed_participants
    if total<=0 or passed<=0 or participated<=0:
        raise ValueError('At least one student must pass and at least one must participate.')
    prior=participated/total
    likelihood=passed_participants/participated
    evidence=passed/total
    reverse=passed_participants/passed
    return {'total':total,'passed_total':passed,'participant_total':participated,
            'prior':prior,'likelihood':likelihood,'evidence':evidence,
            'posterior':reverse,
            'bayes_check':likelihood*prior/evidence}

def discrete_moments(values:list[float],probabilities:list[float]):
    x=np.asarray(values,dtype=float);p=np.asarray(probabilities,dtype=float)
    if len(x)!=len(p) or len(x)<2 or np.any(p<0) or not np.isclose(sum(p),1):
        raise ValueError('Enter matching values and probabilities that sum to one.')
    mean=float(np.dot(x,p));var=float(np.dot((x-mean)**2,p))
    return {'mean':mean,'variance':var,'sd':math.sqrt(var)}


def discrete_distribution(model:str,n:int=3,p:float=.5,lam:float=3,k:int=2,tail:str='Exactly'):
    if k<0 or not 0<=p<=1 or n<1 or lam<=0:raise ValueError('Check trials, success probability, event rate, and target count.')
    if model=='Binomial':
        if k>n and tail=='Exactly':answer=0.
        else:answer={'Exactly':stats.binom.pmf,'At most':stats.binom.cdf,'At least':lambda x,n,p:stats.binom.sf(x-1,n,p)}[tail](k,n,p)
        x=np.arange(n+1);mass=stats.binom.pmf(x,n,p);mean=n*p;variance=n*p*(1-p)
    elif model=='Poisson':
        answer={'Exactly':stats.poisson.pmf,'At most':stats.poisson.cdf,'At least':lambda x,mu:stats.poisson.sf(x-1,mu)}[tail](k,lam)
        x=np.arange(0,min(100,max(k+2,math.ceil(lam+5*math.sqrt(lam))+1))+1);mass=stats.poisson.pmf(x,lam);mean=variance=lam
    else:raise ValueError('Choose a supported count distribution.')
    return {'probability':float(answer),'mean':float(mean),'variance':float(variance),'x':x,'mass':mass}


def normal_probability(mu:float,sigma:float,left:float,right:float,kind:str):
    if sigma<=0:raise ValueError('Standard deviation must be positive.')
    if kind=='Between' and left>=right:raise ValueError('The lower value must be smaller than the upper value.')
    result=stats.norm.cdf(left,mu,sigma) if kind=='Below' else stats.norm.sf(left,mu,sigma) if kind=='Above' else (stats.norm.cdf(right,mu,sigma)-stats.norm.cdf(left,mu,sigma))
    return {'probability':float(result),'z_left':(left-mu)/sigma,'z_right':(right-mu)/sigma,'mean':mu,'sd':sigma}


def exponential_probability(rate:float,t:float,kind='Within'):
    if rate<=0 or t<0:raise ValueError('Rate must be positive and time nonnegative.')
    result=stats.expon.cdf(t,scale=1/rate) if kind=='Within' else stats.expon.sf(t,scale=1/rate)
    return {'probability':float(result),'mean_wait':1/rate,'rate':rate,'time':t}


def sample_means(population:str,n:int,repeats:int,seed:int=331):
    if not 2<=n<=200 or not 20<=repeats<=2000:raise ValueError('Check the sample size and repeat count.')
    rng=np.random.default_rng(seed)
    shape=(repeats,n)
    if population=='Skewed waiting times':all_samples=rng.exponential(10,size=shape);true_mean=10.;true_sd=10.
    elif population=='Uniform 0 to 100':all_samples=rng.uniform(0,100,size=shape);true_mean=50.;true_sd=100/math.sqrt(12)
    else:all_samples=rng.normal(70,15,size=shape);true_mean=70.;true_sd=15.
    means=all_samples.mean(axis=1)
    return means,{'true_mean':true_mean,'true_standard_error':true_sd/math.sqrt(n),'simulated_mean':float(means.mean()),'simulated_se':float(means.std(ddof=1))}


def mean_interval(mean:float,sd:float,n:int,conf:float=.95,known:bool=False):
    if sd<=0 or n<2 or not 0<conf<1:raise ValueError('Standard deviation and sample size must be positive, confidence between 0 and 1.')
    se=sd/math.sqrt(n);df=n-1
    critical=stats.norm.ppf((1+conf)/2) if known else stats.t.ppf((1+conf)/2,df)
    return {'mean':mean,'se':se,'critical':float(critical),'margin':float(critical*se),
            'lower':float(mean-critical*se),'upper':float(mean+critical*se),'df':df,'confidence':conf}


def bootstrap_interval(values,confidence=.95,reps=1500,seed=331):
    x=np.asarray(values,dtype=float)
    if len(x)<4 or not .5<confidence<1:raise ValueError('Need at least four values and a confidence level between 50% and 100%.')
    rng=np.random.default_rng(seed)
    boot=rng.choice(x,size=(reps,len(x)),replace=True).mean(axis=1)
    ci=np.quantile(boot,[(1-confidence)/2,(1+confidence)/2]);return boot,{'lower':float(ci[0]),'upper':float(ci[1]),'mean':float(x.mean()),'se':float(boot.std(ddof=1))}


def single_mean_test(mean:float,sd:float,n:int,reference:float,kind='t',alternative='Two-sided',alpha=.05):
    if sd<=0 or n<2 or not 0<alpha<1:raise ValueError('Enter positive standard deviation, adequate sample size and significance level.')
    se=sd/math.sqrt(n);test_stat=(mean-reference)/se
    dist=stats.norm if kind=='z' else stats.t(df=n-1)
    p=(2*dist.sf(abs(test_stat)) if alternative=='Two-sided' else dist.sf(test_stat) if alternative=='Greater' else dist.cdf(test_stat))
    return {'statistic':float(test_stat),'p':float(p),'se':se,'df':None if kind=='z' else n-1,'reject':bool(p<alpha),'alpha':alpha}


def welch_summary(m1:float,s1:float,n1:int,m2:float,s2:float,n2:int,alpha=.05):
    if min(s1,s2)<=0 or min(n1,n2)<2:raise ValueError('Use positive standard deviations and at least two cases per group.')
    v1=s1*s1/n1;v2=s2*s2/n2;se=math.sqrt(v1+v2);t=(m1-m2)/se;df=(v1+v2)**2/(v1*v1/(n1-1)+v2*v2/(n2-1));p=2*stats.t.sf(abs(t),df)
    return {'t':float(t),'p':float(p),'df':float(df),'se':se,'difference':m1-m2,'reject':bool(p<alpha)}


def paired_summary(before,after,alpha=.05):
    b=np.asarray(before,dtype=float);a=np.asarray(after,dtype=float)
    if b.shape!=a.shape or len(a)<3:raise ValueError('Use equal-length before and after lists of at least three participants.')
    delta=a-b;sd=delta.std(ddof=1)
    if sd<=0:raise ValueError('The differences need some variation for this test.')
    t=delta.mean()/(sd/math.sqrt(len(a)));p=2*stats.t.sf(abs(t),len(a)-1)
    return {'t':float(t),'p':float(p),'df':len(a)-1,'difference':float(delta.mean()),'se':float(sd/math.sqrt(len(a))),'reject':bool(p<alpha),'differences':delta}


def anova_groups(groups:dict[str,list[float]]):
    values=[np.asarray(x,dtype=float) for x in groups.values()]
    if len(values)<3 or any(len(v)<2 for v in values):raise ValueError('Need three or more groups of at least two observations.')
    if np.allclose(np.concatenate(values),np.concatenate(values)[0]):raise ValueError('All observations are identical; F is undefined.')
    n=sum(map(len,values));k=len(values);grand=float(np.concatenate(values).mean())
    ss_between=sum(len(v)*(v.mean()-grand)**2 for v in values)
    ss_within=sum(((v-v.mean())**2).sum() for v in values)
    if ss_within==0:raise ValueError('Within-group variance is zero; F is undefined for this example.')
    ms_between=ss_between/(k-1);ms_within=ss_within/(n-k);F=ms_between/ms_within;p=stats.f.sf(F,k-1,n-k)
    return {'grand_mean':grand,'ss_between':float(ss_between),'ss_within':float(ss_within),'df_between':k-1,'df_within':n-k,'ms_between':float(ms_between),'ms_within':float(ms_within),'F':float(F),'p':float(p),'means':{label:float(v.mean()) for label,v in zip(groups,values)}}
