"""Version 6 teaching clarity and compatibility checks."""
from pathlib import Path
import numpy as np
from lessons import WEEKS
from course_guidance import MOTIVATION,CONCLUSIONS

ROOT=Path(__file__).resolve().parents[1]

def test_week_two_examples_are_correct():
    a=np.array([60,65,70,75,80],dtype=float)
    b=np.array([50,60,70,80,90],dtype=float)
    assert a.mean()==b.mean()==70
    assert np.isclose(a.std(ddof=1),np.sqrt(62.5))
    assert np.isclose(b.std(ddof=1),np.sqrt(250))
    assert b.std(ddof=1)>a.std(ddof=1)

def test_removed_wordy_or_duplicate_week_two_text():
    source=(ROOT/'data_practice.py').read_text()
    assert 'Does the mean alone describe spread?' not in source
    assert 'every distance from the mean is doubled' not in source
    assert 'Question 2. Compare examination scores for two classes.' in source
    assert "Class A scores" in source and "Class B scores" in source
    assert "Sample standard deviation" in (ROOT/'app.py').read_text()

def test_lab_starts_at_exercise_not_repeated_introduction():
    source=(ROOT/'app.py').read_text()
    lab=source.split("elif nav=='Wednesday Lab':",1)[1].split("elif nav=='Group Assignment':",1)[0]
    assert 'week_motivation' not in lab
    analysis=source.split('def draw_analysis(',1)[1].split('def ',1)[0]
    for repeated in ['Learning goal:', 'Key terms for this lab','Explore the results with the class']:
        assert repeated not in analysis

def test_weekly_motivations_and_group_assignments_are_short_and_complete():
    assert len(WEEKS)==15
    for w in range(1,16):
        assert len(CONCLUSIONS[w])==3
        assert len(WEEKS[w]['task'])<230
        assert len(MOTIVATION[w]['reason'])<195
        assert 'What We Learned Today' not in WEEKS[w]['task']
