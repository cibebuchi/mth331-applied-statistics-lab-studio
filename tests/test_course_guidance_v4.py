"""The motivations and conclusions must match every week and remain pedagogically accurate."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pytest
from course_guidance import MOTIVATION,CONCLUSIONS,validate
from question_engine import sample_means,mean_interval
from scipy import stats

# Avoid importing app.py, which would run Streamlit.
EXPECTED_OUTCOME_COUNTS={week:3 for week in range(1,16)}


def test_all_weeks_have_motivation_and_three_matching_conclusions():
    validate({i:['Goal one','Goal two','Goal three'] for i in range(1,16)})
    assert all(len(CONCLUSIONS[week])==EXPECTED_OUTCOME_COUNTS[week] for week in range(1,16))
    assert all(len(MOTIVATION[week]['reason'].strip())>45 for week in range(1,16))


def test_catching_missing_or_extra_conclusions():
    with pytest.raises(ValueError):
        validate({i:['Only one goal'] for i in range(1,16)})


def test_sampling_conclusion_explains_predicted_vs_observed():
    material=' '.join(CONCLUSIONS[7]).lower()
    for key in ['theoretical standard error','observed spread','population','sample means']:
        assert key in material
    _,x=sample_means('Normal exam scores',25,1500,seed=42)
    assert x['true_standard_error']==pytest.approx(15/5)
    assert abs(x['simulated_se']-x['true_standard_error'])/x['true_standard_error']<0.1


def test_t_interval_concept_matches_calculation():
    assert 'population standard deviation is unknown' in MOTIVATION[9]['reason'].lower()
    x=mean_interval(70,10,25,.95,known=False)
    assert x['df']==24
    assert x['critical']==pytest.approx(stats.t.ppf(.975,24))
    assert x['critical']>stats.norm.ppf(.975)


def test_probability_motivation_distinguishes_model_and_inference():
    assert 'population parameters' in MOTIVATION[5]['caution'].lower()
    assert 'poisson' in MOTIVATION[5]['reason'].lower()
    assert 'conditional probabilities' in MOTIVATION[4]['caution'].lower()


def test_exp_waiting_assumptions_explicit():
    assert 'arbitrary' in MOTIVATION[6]['caution'].lower()
    assert 'constant' in MOTIVATION[6]['reason'].lower() or 'arrival' in MOTIVATION[6]['reason'].lower()
