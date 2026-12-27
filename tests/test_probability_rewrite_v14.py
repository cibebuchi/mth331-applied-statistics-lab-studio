"""Protect the instructor's Week 4/5/6 screenshot-driven corrections."""
import io
import math
import pytest
from scipy import stats
from test_guided_click_workflow_v10 import InteractiveUI
import guided_studio
import group_probability as gp
from group_studio import RESEARCH_TASKS, _slides


def test_bayes_slide_formula_and_feasible_input_validation():
    assert gp.bayes_probability(.2,.6,.3) == pytest.approx(.4)
    for item in gp.BAYES_QUESTIONS:
        result=gp.bayes_probability(item['prior'],item['likelihood'],item['evidence'])
        assert 0 <= result <= 1
    with pytest.raises(ValueError,match='do not fit'):
        gp.bayes_probability(.9,.9,.1)
    with pytest.raises(ValueError):
        gp.bayes_probability(.2,.6,0)


def test_each_bayes_question_independently_saves_own_answer(monkeypatch):
    ui=InteractiveUI();monkeypatch.setattr(gp,'st',ui)
    for i,item in enumerate(gp.BAYES_QUESTIONS):
        ui.session_state['friday_question_4']=i
        ui.clicked='Calculate using Bayes’ theorem'
        gp.friday_probability_workspace(4)
        assert ui.clicked is None
    evidence=list(ui.session_state['group_evidence_4'].values())
    assert len(evidence)==6
    assert all('P(A | B)' in entry['results'] for entry in evidence)
    assert evidence[0]['results']['P(A | B)']==pytest.approx(.4)


def test_count_questions_six_independent_with_correct_models(monkeypatch):
    ui=InteractiveUI();monkeypatch.setattr(gp,'st',ui)
    for i,item in enumerate(gp.COUNT_QUESTIONS):
        ui.session_state['friday_question_5']=i
        ui.session_state[f'g5_q{i}_model']=item['model']
        ui.clicked='Calculate and explain this question'
        gp.friday_probability_workspace(5)
        assert ui.clicked is None
    saved=list(ui.session_state['group_evidence_5'].values())
    assert len(saved)==6
    assert [s['results']['Model'] for s in saved]==['Binomial']*3+['Poisson']*3
    assert saved[0]['results']['Probability']==pytest.approx(stats.binom.pmf(7,10,.7),abs=1e-6)
    assert saved[1]['results']['Probability']==pytest.approx(stats.binom.sf(5,8,.75),abs=1e-6)
    assert saved[3]['results']['Probability']==pytest.approx(stats.poisson.pmf(2,3),abs=1e-6)
    assert all(s['results']['Probability'] <= 1 for s in saved)


def test_wrong_model_does_not_save_spurious_results(monkeypatch):
    ui=InteractiveUI();monkeypatch.setattr(gp,'st',ui)
    ui.session_state['friday_question_5']=0
    ui.session_state['g5_q0_model']='Poisson'
    ui.clicked='Calculate and explain this question'
    gp.friday_probability_workspace(5)
    assert not ui.session_state.get('group_evidence_5')


def test_six_independent_normal_and_exponential_questions(monkeypatch):
    ui=InteractiveUI();monkeypatch.setattr(gp,'st',ui)
    for i,item in enumerate(gp.CONTINUOUS_QUESTIONS):
        ui.session_state['friday_question_6']=i
        ui.session_state[f'g6_q{i}_model']=item['model']
        ui.clicked='Calculate and explain this question'
        gp.friday_probability_workspace(6)
        assert ui.clicked is None
    saved=list(ui.session_state['group_evidence_6'].values())
    assert len(saved)==6
    assert saved[0]['results']['P(X≤x)']==pytest.approx(stats.norm.cdf(1),abs=1e-6)
    assert saved[3]['results']['P(T>t)']==pytest.approx(math.exp(-1),abs=1e-6)


def test_week5_last_wednesday_step_is_model_comparison_not_graph(monkeypatch):
    ui=InteractiveUI();monkeypatch.setattr(guided_studio,'st',ui)
    ui.session_state['guided_signature_5_class']=('no-dataset',None,None)
    ui.session_state['guided_step_5_class']=5
    assert ui.paint(5,click='Calculate and explain')
    ui.paint(5)
    assert ui.records, 'A comparison table should be shown to the class'
    table=ui.records[0]
    assert {'Binomial','Poisson','Question'} <= set(table.columns)
    assert not any(name=='pyplot' for name,_ in ui.output)
    assert any('Binomial' in str(args) and 'Poisson' in str(args) for name,args in ui.output if name=='latex')


def test_week4_wednesday_uses_three_slide_probabilities_only(monkeypatch):
    ui=InteractiveUI();monkeypatch.setattr(guided_studio,'st',ui)
    ui.paint(4)
    assert 'Prior P(H)' not in str(ui.output)
    assert 'False-positive' not in str(ui.output)
    ui.session_state['guided_signature_4_class']=('no-dataset',None,None)
    ui.session_state['guided_step_4_class']=4
    assert ui.paint(4,click='Calculate and explain')
    ui.paint(4)
    assert any('Updated probability P(A | B)' in str(args) for name,args in ui.output if name=='write')
    assert not any(name=='pyplot' for name,_ in ui.output)


def test_group_prompts_are_concrete_and_match_independent_questions():
    for week,items in [(4,gp.BAYES_QUESTIONS),(5,gp.COUNT_QUESTIONS),(6,gp.CONTINUOUS_QUESTIONS)]:
        assert len(items)==6
        assert 'six' in ' '.join(RESEARCH_TASKS[week]).lower()
        assert 'formula' in ' '.join(RESEARCH_TASKS[week]).lower()


def test_group_saved_probability_answers_can_export_to_pptx(monkeypatch):
    from pptx import Presentation
    ui=InteractiveUI();monkeypatch.setattr(gp,'st',ui)
    for index in range(6):
        ui.session_state['friday_question_4']=index
        ui.clicked='Calculate using Bayes’ theorem'
        gp.friday_probability_workspace(4)
    slide_bytes=_slides(4,{'group':'Demo group','question':'Bayes updated belief'},
                        ui.session_state['group_evidence_4'],{}, {})
    prs=Presentation(io.BytesIO(slide_bytes))
    assert len(prs.slides)>5
    all_text='\n'.join(shape.text for slide in prs.slides for shape in slide.shapes if shape.has_text_frame)
    assert 'Question 1' in all_text and 'Question 6' in all_text
