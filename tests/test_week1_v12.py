"""Instructor-requested changes: Week 1 scope, displays, small optional practice."""
from pathlib import Path
from lessons import WEEKS, bank_for_week
from course_guidance import CONCLUSIONS, MOTIVATION
from guided_studio import PROMPTS
from group_studio import RESEARCH_QUESTIONS, RESEARCH_TASKS

ROOT=Path(__file__).resolve().parents[1]
APP=(ROOT/'app.py').read_text()
GUIDED=(ROOT/'guided_studio.py').read_text()

def test_week_1_scope_is_data_and_graphs_not_sampling_or_scatterplots():
    week1_text=' '.join([WEEKS[1]['aim'],*WEEKS[1]['terms'],*CONCLUSIONS[1],
                         MOTIVATION[1]['reason'],MOTIVATION[1]['caution']]).lower()
    assert 'population' not in week1_text
    assert 'sample' not in week1_text
    assert 'scatterplot' not in week1_text
    assert 'scatterplot' not in ' '.join(PROMPTS[1]).lower()
    assert len(PROMPTS[1])==5
    assert 'across categories' in PROMPTS[1][-1]
    assert 'Group-mean bar chart' in GUIDED or 'Bar chart of group averages' in GUIDED
    assert 'Boxplot by category' in GUIDED
    assert 'scatterplot' in ' '.join(PROMPTS[12]).lower()

def test_week_1_quick_practice_is_brief_and_appropriate():
    quick=bank_for_week(1)[:3]
    assert len(quick)==3
    assert all('population' not in q['question'].lower() for q in quick)
    assert "questions=bank_for_week(week)[:3]" in APP
    assert "show_question_lab(week,'demo')" not in APP[APP.index('def short_optional_practice'):]
    assert "draw_analysis(week,'demo')" not in APP[APP.index('def short_optional_practice'):]

def test_group_question_parts_are_short_and_available_without_class_gate():
    assert len(RESEARCH_TASKS[1]) == 4
    assert 'boxplots' in RESEARCH_TASKS[1][3].lower()
    assert 'mean' in RESEARCH_QUESTIONS[1].lower()
    assert "st.button('Group Assignment · Open anytime'" in APP
    assert "current in class_path and class_path.index(current)>completed" in APP
    assert "st.session_state['_page_week']=page" in APP
    assert "st.session_state['_page_week']=next_title" in APP
