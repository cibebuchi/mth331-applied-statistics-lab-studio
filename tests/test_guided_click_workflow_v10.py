"""Interactive offline regression test for the instructor-reported UI failure.

Uses a Streamlit widget simulation because Streamlit is unavailable in this
build environment; tests click -> rerun -> rendered output and navigation.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import types

# Import guided code with a Streamlit double (other legacy tests do the same).
sys.modules.setdefault('streamlit', types.ModuleType('streamlit'))
import guided_studio
from guided_studio import student_input_values, result_fingerprint


class RerunRequested(Exception):
    pass


class WidgetContext:
    def __init__(self, ui):
        self.ui = ui
    def __enter__(self):
        return self.ui
    def __exit__(self, exc_type, exc, tb):
        return False


class InteractiveUI:
    def __init__(self):
        self.session_state = {}
        self.clicked = None
        self.output = []
        self.buttons = []
        self.records = []

    def _value(self, label, default, key=None):
        if key:
            if key not in self.session_state:
                self.session_state[key] = default
            return self.session_state[key]
        return default

    def selectbox(self, label, options, *args, **kwargs):
        opts = list(options)
        return self._value(label, opts[kwargs.get('index', 0)], kwargs.get('key'))

    def radio(self, label, options, *args, **kwargs):
        return self._value(label, list(options)[kwargs.get('index', 0)], kwargs.get('key'))

    def slider(self, label, *args, **kwargs):
        return self._value(label, kwargs.get('value', args[2] if len(args) > 2 else args[0]), kwargs.get('key'))

    def number_input(self, label, *args, **kwargs):
        return self._value(label, kwargs.get('value', args[2] if len(args) > 2 else args[0] if args else 0), kwargs.get('key'))

    def multiselect(self, label, options, *args, **kwargs):
        return self._value(label, kwargs.get('default', []), kwargs.get('key'))

    def file_uploader(self, *args, **kwargs):
        return self.session_state.get(kwargs.get('key'))

    def button(self, label, *args, **kwargs):
        self.buttons.append((label, kwargs.get('disabled', False)))
        if not kwargs.get('disabled') and label == self.clicked:
            self.clicked = None
            return True
        return False

    def rerun(self):
        raise RerunRequested()

    def expander(self, *args, **kwargs):
        return WidgetContext(self)

    def columns(self, n, *args, **kwargs):
        return [WidgetContext(self) for _ in range(n if isinstance(n, int) else len(n))]

    def dataframe(self, frame, *args, **kwargs):
        self.records.append(frame.copy())

    def __getattr__(self, name):
        if name in ('progress', 'markdown', 'write', 'caption', 'success', 'info', 'warning', 'latex', 'pyplot', 'download_button'):
            def record(*args, **kwargs):
                self.output.append((name, args))
                if name == 'download_button':
                    return False
            return record
        if name in ('error', 'stop'):
            def fail(*args, **kwargs):
                raise AssertionError(f'{name}: {args}')
            return fail
        raise AttributeError(name)

    def paint(self, week, mode='class', click=None, scenario_index=None, assigned_part=None):
        self.clicked = click
        self.output = []
        self.buttons = []
        self.records = []
        try:
            guided_studio.guided_lab(week, mode, assigned_part=assigned_part, scenario_index=scenario_index)
        except RerunRequested:
            return True
        assert self.clicked is None or click is None, f'Button was missing or disabled: {click}'
        return False


def test_clicking_calculate_keeps_result_revealed():
    state = {'gcol_1_class': 'exam_score', 'guided_step_1_class': 0, 'guided_reveal_1_class': 'old'}
    first = result_fingerprint(1, 'class', None, 'Student scores', 'exam_score', 0, state)
    state['guided_reveal_1_class'] = first
    state['guided_done_1_class'] = True
    state['guided_data_commit_1_class'] = {'identity': 'builtin:student_demo.csv'}
    state['next_1_class'] = True
    assert result_fingerprint(1, 'class', None, 'Student scores', 'exam_score', 0, state) == first
    assert 'guided_reveal_1_class' not in student_input_values(state, '1_class')


def test_week_one_confirm_preview_calculate_and_advance(monkeypatch):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    ui.paint(1)
    assert ('Use this dataset', False) in ui.buttons
    assert not ui.records, 'Data must not appear until the instructor confirms it.'
    assert ui.paint(1, click='Use this dataset')
    ui.paint(1)
    assert any('Examination score' in df.columns for df in ui.records)
    assert any('Variable' in df.columns and 'Type' in df.columns for df in ui.records)
    assert ('Start guided calculations →', False) in ui.buttons
    assert ui.paint(1, click='Start guided calculations →')
    ui.paint(1)
    assert ('Calculate and explain', False) in ui.buttons
    assert ('✓ Complete this step →', True) in ui.buttons
    assert ui.paint(1, click='Calculate and explain')
    ui.paint(1)
    assert any('Observations / rows' in str(args) for name, args in ui.output if name == 'write')
    assert ('✓ Complete this step →', False) in ui.buttons
    assert ui.paint(1, click='✓ Complete this step →')
    ui.paint(1)
    assert ui.session_state['guided_step_1_class'] == 1
    assert ('Calculate and explain', False) in ui.buttons
    assert ui.paint(1, click='Calculate and explain')
    ui.paint(1)
    assert any('Mean' in str(args) for name, args in ui.output if name == 'write')
    assert any(name == 'latex' for name, args in ui.output)
    assert ('✓ Complete this step →', False) in ui.buttons


def test_dataset_change_requires_reconfirmation(monkeypatch):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    assert ui.paint(2, click='Use this dataset')
    assert ui.paint(2, click='Start guided calculations →')
    ui.paint(2)
    ui.session_state['gdata_2_class'] = 'iris_real.csv'
    ui.paint(2)
    assert ('Use this dataset', False) in ui.buttons
    assert not ui.records
    assert ('Calculate and explain', False) not in ui.buttons
    assert ui.paint(2, click='Use this dataset')
    ui.paint(2)
    assert any('Sepal width (cm)' in df.columns for df in ui.records)
    assert ui.session_state['guided_step_2_class'] == 0
    assert ('Start guided calculations →', False) in ui.buttons


def test_group_data_also_needs_preview(monkeypatch):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    ui.paint(12, mode='group')
    assert ('Use this dataset', False) in ui.buttons
    assert ui.paint(12, mode='group', click='Use this dataset')
    ui.paint(12, mode='group')
    assert ui.records
    assert ('Start guided calculations →', False) in ui.buttons


def test_probability_week_without_dataset_still_reveals(monkeypatch):
    ui = InteractiveUI()
    monkeypatch.setattr(guided_studio, 'st', ui)
    ui.paint(3)
    assert ('Calculate and explain', False) in ui.buttons
    assert ui.paint(3, click='Calculate and explain')
    ui.paint(3)
    assert any('Theoretical probability' in str(args) for name, args in ui.output if name == 'write')
    assert ('✓ Complete this step →', False) in ui.buttons


def test_each_teaching_week_reaches_finished_lab(monkeypatch):
    # Protect every Wednesday section from the original self-invalidating
    # reveal state bug, including graphs and later distribution questions.
    for week, tasks in guided_studio.PROMPTS.items():
        ui = InteractiveUI()
        monkeypatch.setattr(guided_studio, 'st', ui)
        if week in (1, 2, 7, 9, 10, 11, 12, 13, 14):
            assert ui.paint(week, click='Use this dataset')
            assert ui.paint(week, click='Start guided calculations →')
        for i in range(len(tasks)):
            ui.paint(week)
            assert ('Calculate and explain', False) in ui.buttons, (week, i)
            assert ui.paint(week, click='Calculate and explain'), (week, i)
            ui.paint(week)
            if i < len(tasks) - 1:
                assert ('✓ Complete this step →', False) in ui.buttons, (week, i)
                assert ui.paint(week, click='✓ Complete this step →'), (week, i)
            else:
                assert ui.paint(week, click='✓ Finish Wednesday Lab'), (week, i)
        assert ui.session_state[f'guided_done_{week}_class'] is True, week
