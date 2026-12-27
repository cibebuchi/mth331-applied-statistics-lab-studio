"""Guard the teaching structure and human-readable labels requested by the instructor."""
from pathlib import Path
from course_guidance import MOTIVATION
from lessons import WEEKS
import sys, types
sys.modules.setdefault("streamlit", types.ModuleType("streamlit"))  # Functions under test do not invoke the UI
from visual_studio import nice, shown_df
import pandas as pd

BASE=Path(__file__).resolve().parents[1]
APP=(BASE/'app.py').read_text(encoding='utf-8')
GUIDED=(BASE/'guided_studio.py').read_text(encoding='utf-8')
GROUP=(BASE/'group_studio.py').read_text(encoding='utf-8')

def test_weekly_navigation_starts_with_restored_introduction():
    assert "class_path=['Today’s Class','Wednesday Lab','What We Learned Today','Wrap-Up']" in APP
    assert "if st.button('Group Assignment · Open anytime'" in APP
    assert "st.session_state['_stage_week']=0" in APP
    assert "elif nav=='Today’s Class':\n    today(week)" in APP
    assert "st.tabs(['Motivation','Learning Outcomes','Weekly Activities'])" in APP
    assert "week_motivation(week)" in APP
    assert "st.markdown('### Motivation for Today’s Class')" in APP
    assert "if week in (8,15)" in APP

def test_15_week_introduction_content_is_preserved():
    assert len(WEEKS)==len(MOTIVATION)==15
    for week in range(1,16):
        for field in ('reason','use','caution'):
            assert MOTIVATION[week][field].strip()

def test_unwanted_slogans_absent_from_on_screen_app():
    assert 'These are practice calculations following Monday’s slides.' not in APP
    assert 'Monday: lecture slides (outside app)' not in APP
    assert 'Monday: instructor slides only' not in APP
    assert 'Version 6: Short explanations' not in APP

def test_no_raw_csv_labels_for_students_in_guided_flow():
    assert nice('exam_score') == 'Examination score'
    assert nice('study_hours') == 'Study hours'
    assert nice('petal_length_cm') == 'Petal length (cm)'
    assert list(shown_df(pd.DataFrame({'exam_score':[85]})).columns)==['Examination score']
    assert "format_func=nice,key=f'gcol_{key}'" in GUIDED
    assert "st.dataframe(shown_df(df.head(7))" in GUIDED
    assert "ax.set(xlabel=nice(xname)" in GUIDED

def test_friday_group_presentation_flow_remains():
    assert "st.tabs(['1 · Research question','2 · Calculations and graphs','3 · Notebook and PowerPoint'])" in GROUP
    assert "Download editable Friday PowerPoint" in GROUP
    assert "does not submit to Canvas" in GROUP
    assert 'record_id=evidence_key(week,assigned_part' in GUIDED
