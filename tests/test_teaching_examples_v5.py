"""Meaningful classroom calculations in the beginner Bayes and probability units."""
import pytest
from question_engine import bayes_from_student_counts, discrete_moments, discrete_distribution, normal_probability, exponential_probability


def test_reversed_conditional_for_study_workshop():
    x=bayes_from_student_counts(48,12,16,24)
    assert x['total']==100
    assert x['passed_total']==64
    assert x['prior']==pytest.approx(.60)
    assert x['likelihood']==pytest.approx(.80)
    assert x['posterior']==pytest.approx(.75)
    assert x['bayes_check']==pytest.approx(x['posterior'])
    assert x['posterior']!=pytest.approx(x['likelihood'])

@pytest.mark.parametrize('counts,passed,probability',[
 ((54,16,18,12),72,.75),
 ((63,17,8,12),71,63/71),
 ((42,18,18,22),60,.7),
 ((55,15,12,18),67,55/67),
 ((36,14,21,29),57,36/57),
])
def test_all_alternate_bayes_examples(counts,passed,probability):
    x=bayes_from_student_counts(*counts)
    assert x['passed_total']==passed
    assert x['posterior']==pytest.approx(probability)
    assert x['bayes_check']==pytest.approx(probability)

@pytest.mark.parametrize('counts',[(0,0,0,0),(0,30,0,70),(0,0,1,99),(-1,30,20,51),(1.5,30,20,51)])
def test_invalid_bayes_tables_fail_friendly(counts):
    with pytest.raises(ValueError):bayes_from_student_counts(*counts)


def test_expected_value_for_late_assignments():
    data=discrete_moments([0,1,2],[.2,.5,.3])
    assert data['mean']==pytest.approx(1.1)
    assert data['variance']==pytest.approx(.49)


def test_count_and_waiting_models_match_context():
    assert discrete_distribution('Binomial',n=3,p=.5,k=2)['probability']==pytest.approx(.375)
    assert discrete_distribution('Poisson',lam=3,k=2)['probability']==pytest.approx(.22404180765)
    assert normal_probability(70,10,80,90,'Below')['probability']==pytest.approx(.8413447461)
    assert exponential_probability(3,.5,'Within')['probability']==pytest.approx(.77686983985)
