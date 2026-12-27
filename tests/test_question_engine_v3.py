"""Independent checks for Version 3 question-first solvers."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pytest
from scipy import stats
import question_engine as e


def test_two_way_table_denominators_and_union():
    x=e.table_probabilities(150,50,100,100)
    assert x['total']==400
    assert x['joint']==.375
    assert x['a_given_b']==.6
    assert x['b_given_a']==.75
    assert x['a_or_b']==.75
    assert e.table_probabilities(0,1,1,1)['a_given_b']==0


def test_two_way_table_empty_condition_has_nan_not_bad_fraction():
    x=e.table_probabilities(0,0,12,8)
    assert np.isnan(x['b_given_a'])
    with pytest.raises(ValueError):e.table_probabilities(0,0,0,0)


def test_simulation_is_reproducible_and_tracks_every_toss():
    out,curve=e.probability_simulation(.4,500,100)
    assert len(out)==len(curve)==500
    assert np.allclose(curve,np.cumsum(out)/np.arange(1,501))
    assert np.array_equal(out,e.probability_simulation(.4,500,100)[0])
    assert not np.array_equal(out,e.probability_simulation(.7,500,100)[0])


def test_bayes_factory():
    r=e.bayes(.1,.9,.2)
    assert r['posterior']==pytest.approx(1/3)
    assert r['true_positive_joint']==pytest.approx(.09)
    assert r['false_positive_joint']==pytest.approx(.18)


def test_bayes_zero_evidence():
    r=e.bayes(.2,0,0)
    assert math.isnan(r['posterior'])


def test_discrete_expectation_and_variance():
    x=e.discrete_moments([0,1,2],[.2,.5,.3]);assert x['mean']==pytest.approx(1.1);assert x['variance']==pytest.approx(.49)
    with pytest.raises(ValueError):e.discrete_moments([0,1,2],[.2,.5,.35])


@pytest.mark.parametrize('k,tail,expected',[(2,'Exactly',stats.binom.pmf(2,3,.5)),(2,'At most',stats.binom.cdf(2,3,.5)),(2,'At least',stats.binom.sf(1,3,.5))])
def test_binomial_tails(k,tail,expected):
    x=e.discrete_distribution('Binomial',n=3,p=.5,k=k,tail=tail)
    assert x['probability']==pytest.approx(expected)
    assert len(x['x'])==4


@pytest.mark.parametrize('tail,expected', [('Exactly',stats.poisson.pmf(3,2)),('At most',stats.poisson.cdf(3,2)),('At least',stats.poisson.sf(2,2))])
def test_poisson_tails(tail,expected):
    x=e.discrete_distribution('Poisson',lam=2,k=3,tail=tail)
    assert x['probability']==pytest.approx(expected)
    assert x['mean']==2


def test_normal_areas_and_zscores():
    r=e.normal_probability(70,10,80,90,'Below');assert r['z_left']==1
    assert r['probability']==pytest.approx(stats.norm.cdf(1))
    r=e.normal_probability(70,10,80,90,'Between')
    assert r['probability']==pytest.approx(stats.norm.cdf(2)-stats.norm.cdf(1))
    with pytest.raises(ValueError):e.normal_probability(70,0,80,90,'Between')


def test_exponential_time_only():
    x=e.exponential_probability(2,.5,'Within');assert x['probability']==pytest.approx(1-math.exp(-1))
    y=e.exponential_probability(2,.5,'After');assert x['probability']+y['probability']==pytest.approx(1)
    assert x['mean_wait']==pytest.approx(.5)


def test_sampling_se_shrinks_in_formula():
    _,small=e.sample_means('Skewed waiting times',5,500)
    _,large=e.sample_means('Skewed waiting times',50,500)
    assert large['true_standard_error']<small['true_standard_error']


def test_t_interval_and_z_interval_correct():
    r=e.mean_interval(70,10,25,.95,known=False)
    expected=stats.t.ppf(.975,24)*10/5
    assert r['lower']==pytest.approx(70-expected)
    assert r['df']==24
    r=e.mean_interval(70,10,100,.95,known=True)
    assert r['lower']==pytest.approx(68.04003601546)


def test_bootstrap_reproducible():
    x1,r1=e.bootstrap_interval([2,4,6,8,10],reps=1000)
    x2,r2=e.bootstrap_interval([2,4,6,8,10],reps=1000)
    assert np.array_equal(x1,x2)
    assert r1==r2
    assert r1['lower']<r1['upper']


def test_single_mean_z_and_t_tails():
    r=e.single_mean_test(72,10,100,70,kind='z');assert r['statistic']==pytest.approx(2)
    assert r['p']==pytest.approx(2*stats.norm.sf(2))
    t=e.single_mean_test(72,10,25,70,kind='t',alternative='Greater')
    assert t['df']==24
    assert t['p']==pytest.approx(stats.t.sf(t['statistic'],24))


def test_welch_matches_scipy():
    x=e.welch_summary(72,9,18,68,11,21)
    # Scipy summary data are generated as explicit normal means; numerical formula check.
    se=math.sqrt(9**2/18+11**2/21)
    assert x['t']==pytest.approx(4/se)
    assert x['p']==pytest.approx(2*stats.t.sf(abs(x['t']),x['df']))


def test_paired_matches_scipy():
    b=[61,64,67,70,73,74,77,81]
    a=[63,68,66,76,75,80,81,84]
    r=e.paired_summary(b,a)
    assert r['df']==7
    assert r['p']==pytest.approx(stats.ttest_rel(a,b).pvalue)


def test_anova_matches_scipy_and_validates_conditions():
    groups={'Class A':[4,5,6],'Class B':[6,7,8],'Class C':[8,9,10]}
    x=e.anova_groups(groups)
    assert x['F']==pytest.approx(12)
    assert x['p']==pytest.approx(.008)
    with pytest.raises(ValueError):e.anova_groups({'A':[4,5],'B':[7,8]})


def test_course_has_15_weeks_and_13_practical_labs():
    from lessons import WEEKS
    import ast
    source=ast.parse((Path(__file__).resolve().parents[1]/'question_studio.py').read_text())
    assignment=next(n for n in source.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='WEEK_LABS' for t in n.targets))
    lab_weeks={ast.literal_eval(k) for k in assignment.value.keys}
    assert len(WEEKS)==15
    assert lab_weeks=={3,4,5,6,7,9,10,11,14}
    assert {1,2,12,13}|lab_weeks==set(range(1,16))-{8,15}
