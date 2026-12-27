from pathlib import Path
import sys
import math
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import stats_engine as e
from lessons import WEEKS, GLOSSARY, bank_for_week


def close(a,b,tol=1e-8): assert abs(a-b)<tol

def test_curriculum_complete():
    assert sorted(WEEKS)==list(range(1,16))
    for w in WEEKS:
        assert all(t in GLOSSARY for t in WEEKS[w]['terms'])
        bank=bank_for_week(w)
        assert len(bank)==(50 if w in (8,15) else 10)
        assert len({q['id'] for q in bank})==len(bank)
        assert all(len(q['options'])==4 and q['options'][q['correct']] for q in bank)


def test_descriptive():
    d=e.descriptive([4,6,8,10,12]);close(d['mean'],8);close(d['sample_variance'],10);close(d['sample_sd'],math.sqrt(10))


def test_conditional():
    df=pd.DataFrame({'A':['yes','yes','no','no'],'B':['yes','no','yes','no']})
    r=e.conditional(df,'A','yes','B','yes');close(r['P(A given B)'],.5);close(r['P(B given A)'],.5)


def test_distribution():
    r=e.discrete(3,.5,2,2,3);close(r['binomial_exact'],.375)
    close(r['poisson_exact'],4*math.exp(-2)/3)
    cont=e.continuous(70,10,80,.25,5);close(cont['z'],1);close(cont['P(X<=x)'],stats.norm.cdf(1))


def test_sampling():
    means,r=e.sampling(np.arange(10),20,300,42)
    assert len(means)==300 and r['simulated_se']>0


def test_confidence_intervals():
    b,r=e.confidence_interval([5,7,9,11,13,15],.95,1000,24)
    assert len(b)==1000 and r['t_low']<r['mean']<r['t_high'] and r['bootstrap_low']<r['bootstrap_high']


def test_one_sample():
    x=[70,71,73,72,74,77,70,74,76,72]
    ours=e.one_sample(x,70)
    ref=stats.ttest_1samp(x,70)
    close(ours['test_statistic'],ref.statistic)
    close(ours['p'],ref.pvalue)
    assert ours['df']==9
    z=e.one_sample(x,70,'greater',10)
    close(z['p'],stats.norm.sf(z['test_statistic']))


def test_paired():
    before=[60,70,65,80,71];after=[64,76,66,81,72]
    ours,d=e.paired(before,after)
    close(ours['p'],stats.ttest_rel(after,before).pvalue)
    assert ours['df']==4


def test_welch():
    a=[5,6,9,11,12];b=[5,5,5,6,7,7]
    ours=e.independent(a,b)
    close(ours['p'],stats.ttest_ind(a,b,equal_var=False).pvalue)
    assert ours['df']>0


def test_correlation_regression():
    x=np.arange(15,dtype=float)
    df=pd.DataFrame({'x':x,'y':4+3*x+np.sin(x),'extra':x*x})
    paired,r=e.pearson(df,'x','y')
    assert .9<r['Pearson r']<1
    d,fit,c,metrics=e.regression(df,'y',['x','extra'])
    assert metrics['R-squared']>.95 and len(c)==3


def test_anova():
    data=pd.DataFrame({'group':['a']*3+['b']*3+['c']*3,'x':[4,5,6,6,7,8,8,9,10]})
    df,table,stat=e.anova(data,'x','group')
    close(stat['F'],12)
    assert stat['df_between']==2 and stat['df_within']==6
    close(stat['p'],stats.f.sf(12,2,6))


def test_control_limits():
    x=list(np.linspace(1,2,25))+[12,13,14]
    r=e.control_limits(x,25)
    assert r['outside_count']==3 and r['baseline_n']==25


def test_datasets_have_matching_tracks():
    root=Path(__file__).resolve().parents[1]
    import json
    mani=json.loads((root/'data'/'manifest.json').read_text())
    for week,meta in WEEKS.items():
        if week in (8,15) or week in (3,5):continue
        assert meta['demo']!=meta['assignment']
        assert meta['demo'] in mani and meta['assignment'] in mani
        a=pd.read_csv(root/'data'/(meta['demo']+'.csv'))
        b=pd.read_csv(root/'data'/(meta['assignment']+'.csv'))
        assert len(a)>5 and len(b)>5
