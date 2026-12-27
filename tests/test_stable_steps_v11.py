"""Ensure a changed input can never silently rewind a Wednesday lesson.

Exercise real button -> Streamlit rerun transitions with the existing offline UI
simulator. A new confirmed dataset is deliberately a separate activity.
"""
import sys
from pathlib import Path
import types
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.modules.setdefault('streamlit', types.ModuleType('streamlit'))
import guided_studio
from test_guided_click_workflow_v10 import InteractiveUI

DATA_WEEKS = (1, 2, 7, 9, 10, 11, 12, 13, 14)


def start(ui, week):
    if week in DATA_WEEKS:
        assert ui.paint(week, click='Use this dataset')
        assert ui.paint(week, click='Start guided calculations →')
    ui.paint(week)


def finish_step(ui, week):
    ui.paint(week)
    if ('Calculate and explain', False) in ui.buttons:
        assert ui.paint(week, click='Calculate and explain')
        ui.paint(week)
    assert ('✓ Complete this step →', False) in ui.buttons
    assert ui.paint(week, click='✓ Complete this step →')


@pytest.mark.parametrize('week', DATA_WEEKS)
def test_changing_primary_variable_on_step_2_keeps_student_on_step_2(monkeypatch, week):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    start(ui, week)
    finish_step(ui, week)
    stepkey=f'guided_step_{week}_class'
    colkey=f'gcol_{week}_class'
    assert ui.session_state[stepkey] == 1
    oldvar=ui.session_state[colkey]
    cols=ui.session_state[f'guided_data_commit_{week}_class']['numeric']
    alternatives=[col for col in cols if col!=oldvar]
    assert alternatives, f'Week {week} dataset needs an alternate numerical variable'
    ui.session_state[colkey]=alternatives[0]
    ui.paint(week)
    assert ui.session_state[stepkey] == 1, f'Week {week} unexpectedly returned to the beginning'
    assert ('Calculate and explain', False) in ui.buttons, 'Changed result must be recalculated'
    assert ('✓ Complete this step →', True) in ui.buttons, 'Cannot advance using a stale result'
    assert ui.paint(week, click='Calculate and explain')
    ui.paint(week)
    assert ui.session_state[stepkey] == 1
    assert ('✓ Complete this step →', False) in ui.buttons


@pytest.mark.parametrize('week,field,new_value', [
    (3,'exp_3_class','Fair die: even'),
    (4,'bayescase_4_class',1),
    (5,'case_5_class_binom',1),
    (6,'case_6_class_normal',1),
    (7,'samplesize_7_class',21),
    (9,'conf_9_class',.90),
    (10,'claim_10_class',55.),
])
def test_changing_a_scenario_or_parameter_does_not_rewind(monkeypatch,week,field,new_value):
    ui=InteractiveUI()
    monkeypatch.setattr(guided_studio,'st',ui)
    start(ui,week)
    finish_step(ui,week)
    assert ui.session_state[f'guided_step_{week}_class']==1
    ui.session_state[field]=new_value
    ui.paint(week)
    assert ui.session_state[f'guided_step_{week}_class']==1, (week,field)
    assert ('Calculate and explain',False) in ui.buttons
    assert ('✓ Complete this step →',True) in ui.buttons
    assert ui.paint(week,click='Calculate and explain')
    ui.paint(week)
    assert ('✓ Complete this step →',False) in ui.buttons


def test_week_1_variable_chart_and_category_changes_never_rewind(monkeypatch):
    ui=InteractiveUI()
    monkeypatch.setattr(guided_studio,'st',ui)
    start(ui,1)
    finish_step(ui,1)             # Data inspection completed
    ui.session_state['gcol_1_class']='study_hours'
    ui.paint(1)
    assert ui.session_state['guided_step_1_class']==1
    finish_step(ui,1)             # Summary statistics completed
    ui.paint(1)                   # Chart step
    assert ui.session_state['guided_step_1_class']==2
    ui.session_state['plottype_1_class']='Pie chart'
    ui.paint(1)
    assert ui.session_state['guided_step_1_class']==2
    finish_step(ui,1)             # Category chart completed
    assert ui.session_state['guided_step_1_class']==3
    ui.paint(1)
    ui.session_state['numplot_1_class']='Boxplot'
    ui.paint(1)
    assert ui.session_state['guided_step_1_class']==3
    assert ('Calculate and explain',False) in ui.buttons
    assert ui.paint(1,click='Calculate and explain')
    ui.paint(1)
    assert ui.paint(1,click='✓ Complete this step →')
    ui.paint(1)
    assert ui.session_state['guided_step_1_class']==4
    ui.session_state['plottype_1_class_group']='Bar chart of group averages'
    assert ui.paint(1,click='Calculate and explain')
    ui.paint(1)
    assert ui.paint(1,click='✓ Finish Wednesday Lab')
    assert ui.session_state['guided_done_1_class'] is True
    # A final-step edit should clear completion without losing progress.
    ui.session_state['plottype_1_class_group']='Boxplot by category'
    ui.paint(1)
    assert ui.session_state['guided_step_1_class']==4
    assert ui.session_state['guided_done_1_class'] is False
    assert ('Calculate and explain',False) in ui.buttons


def test_previous_step_and_restart_are_explicit_controls(monkeypatch):
    ui=InteractiveUI()
    monkeypatch.setattr(guided_studio,'st',ui)
    start(ui,2)
    finish_step(ui,2)
    finish_step(ui,2)
    assert ui.session_state['guided_step_2_class']==2
    assert ui.paint(2,click='← Previous step')
    assert ui.session_state['guided_step_2_class']==1
    assert ui.paint(2,click='← Previous step')
    assert ui.session_state['guided_step_2_class']==0


def test_new_dataset_still_requires_explicit_confirmation_and_resets(monkeypatch):
    ui=InteractiveUI()
    monkeypatch.setattr(guided_studio,'st',ui)
    start(ui,1)
    finish_step(ui,1)
    assert ui.session_state['guided_step_1_class']==1
    ui.session_state['gdata_1_class']='iris_real.csv'
    ui.paint(1)
    assert ('Use this dataset',False) in ui.buttons
    assert ui.session_state['guided_step_1_class']==1, 'Merely selecting a dataset should not rewind the lesson'
    assert ui.paint(1,click='Use this dataset')
    assert ui.session_state['guided_step_1_class']==0, 'Confirming a different dataset starts a fresh analysis'
    ui.paint(1)
    assert ('Start guided calculations →',False) in ui.buttons


def test_group_switching_to_another_assigned_question_can_start_new_analysis(monkeypatch):
    ui=InteractiveUI()
    monkeypatch.setattr(guided_studio,'st',ui)
    # Group question changes are intentionally different from classroom
    # inputs: they begin an independent question's analysis.
    assert ui.paint(3,'group',click='Calculate and explain',scenario_index=0)
    ui.paint(3,'group',scenario_index=0)
    assert ui.paint(3,'group',click='✓ Complete this step →',scenario_index=0)
    assert ui.session_state['guided_step_3_group']==1
    ui.paint(3,'group',scenario_index=1)
    assert ui.session_state['guided_step_3_group']==0
