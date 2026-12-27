"""Guard the simplified Friday group assignment and independently selectable analyses."""
from pathlib import Path

import pytest
from test_guided_click_workflow_v10 import InteractiveUI, RerunRequested
import guided_studio
import group_studio
import group_week1
from group_studio import RESEARCH_QUESTIONS, RESEARCH_TASKS

ROOT = Path(__file__).resolve().parents[1]


def test_all_research_briefs_short_and_numbered_without_subtask_selector():
    assert set(RESEARCH_QUESTIONS) == set(RESEARCH_TASKS) == set(guided_studio.PROMPTS)
    assert all(3 <= len(tasks) <= 4 for tasks in RESEARCH_TASKS.values())
    assert 'ANALYSIS_PARTS' not in (ROOT / 'group_studio.py').read_text()
    assert 'Choose a group analysis question' not in (ROOT / 'group_studio.py').read_text()
    assert 'Research question for the whole group' not in (ROOT / 'group_studio.py').read_text()
    for word in ['numerical', 'skew', 'categories']:
        assert word in RESEARCH_QUESTIONS[1].lower()
    assert '3 · Notebook and PowerPoint' in (ROOT / 'group_studio.py').read_text()


def test_week1_workspace_explicit_saved_results_across_variables(monkeypatch):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    monkeypatch.setattr(group_week1, 'st', ui)

    def paint(click=None):
        ui.clicked = click
        ui.buttons, ui.records, ui.output = [], [], []
        try:
            group_week1.week1_group_workspace()
        except RerunRequested:
            return True
        assert ui.clicked is None or click is None, f'Missing or disabled: {click}'
        return False

    paint()
    assert ('Use this dataset', False) in ui.buttons
    assert paint('Use this dataset')
    paint()
    assert ('Start guided calculations →', False) in ui.buttons
    assert paint('Start guided calculations →')
    paint()
    assert ('Show and save dataset summary', False) in ui.buttons
    paint('Show and save dataset summary')
    first = ui.session_state['group_evidence_1']
    assert any('Categorical variables' in item['results'] for item in first.values())

    paint('Calculate mean and median')
    assert any('Mean' in str(item['results']) for item in ui.session_state['group_evidence_1'].values())
    before = len(ui.session_state['group_evidence_1'])
    ui.session_state['week1_group_numerical'] = 'exam_score'
    paint('Calculate mean and median')
    assert len(ui.session_state['group_evidence_1']) > before
    assert ('Show distribution graph', False) in ui.buttons
    paint('Show distribution graph')
    assert len(ui.session_state['group_figures_1']) >= 1
    paint('Show boxplots by category')
    assert len(ui.session_state['group_figures_1']) >= 2
    saved = ui.session_state['group_evidence_1']
    assert any('boxplot' in item['question'].lower() for item in saved.values())
    assert any('across categories' in item['question'].lower() for item in saved.values())
    assert any('Mean, median' in item['question'] for item in saved.values())
    assert any('Describe the dataset' in item['question'] for item in saved.values())


@pytest.mark.parametrize('week', [3, 4, 5, 6, 12, 13, 14])
def test_group_research_questions_match_existing_lab_topics(week):
    assert RESEARCH_QUESTIONS[week]
    assert len(RESEARCH_TASKS[week]) <= 4
    if week == 4: assert 'prior' in ' '.join(RESEARCH_TASKS[week]).lower()
    if week == 5: assert 'poisson' in ' '.join(RESEARCH_TASKS[week]).lower()
    if week == 12: assert 'kendall' in ' '.join(RESEARCH_TASKS[week]).lower()


def test_week5_and_week6_generic_group_questions_calculate_correctly(monkeypatch):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    for week in (5, 6):
        ui.session_state.clear()
        ui.paint(week, mode='group')
        assert ui.paint(week, mode='group', click='Calculate and explain')
        ui.paint(week, mode='group')
        for _ in range(len(guided_studio.PROMPTS[week]) - 1):
            assert ui.paint(week, mode='group', click='✓ Complete this step →')
            ui.paint(week, mode='group')
            assert ui.paint(week, mode='group', click='Calculate and explain')
            ui.paint(week, mode='group')
        values = list(ui.session_state[f'group_evidence_{week}'].values())
        assert values, f'Week {week} should record evidence for notebook'
        assert any('P(' in str(item['results']) for item in values)


def test_week1_group_powerpoint_includes_all_saved_charts(monkeypatch):
    import io
    from pptx import Presentation
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    monkeypatch.setattr(group_week1, 'st', ui)
    def action(click=None):
        ui.clicked = click
        try:
            group_week1.week1_group_workspace()
        except RerunRequested:
            pass
    action('Use this dataset')
    action('Start guided calculations →')
    action('Calculate mean and median')
    action('Show distribution graph')
    action('Show boxplots by category')
    slides = group_studio._slides(1, {'question':RESEARCH_QUESTIONS[1], 'group':'Test group'},
                                ui.session_state['group_evidence_1'],
                                ui.session_state['group_figures_1'], {})
    presentation = Presentation(io.BytesIO(slides))
    assert len(presentation.slides) >= 7
    chart_shapes = sum(int(shape.shape_type == 13) for slide in presentation.slides for shape in slide.shapes)
    assert chart_shapes >= 2, 'PowerPoint should include both group figures'
    body = '\n'.join(shape.text for slide in presentation.slides for shape in slide.shapes if shape.has_text_frame)
    assert RESEARCH_QUESTIONS[1] in body
