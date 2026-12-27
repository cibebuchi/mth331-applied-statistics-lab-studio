"""Click-level offline checks for opening Friday first and revisiting unlocked pages."""
import sys
import runpy
from pathlib import Path
from smoke_ui_offline import FakeStreamlit
ROOT=Path(__file__).resolve().parents[1]

def main():
    fake=FakeStreamlit();sys.modules['streamlit']=fake
    fake.week=1
    fake.session_state['_previous_week']=1
    fake.session_state['_stage_week']=0
    fake.session_state['_page_week']='Today’s Class'
    clicked=[]
    def press(label,*args,**kw):
        clicked.append((label,kw.get('disabled',False)))
        return label==fake.to_click and not kw.get('disabled',False)
    fake.button=press
    # A sidebar click also returns from independent study to the class view.
    fake.session_state['extra_1']='Learning Library'
    fake.to_click='Group Assignment · Open anytime'
    runpy.run_path(str(ROOT/'app.py'),run_name='__group_start__')
    assert fake.session_state['_stage_week']==0
    assert fake.session_state['_page_week']=='Group Assignment'
    assert fake.session_state['extra_1']=='Class sequence'
    fake.to_click=''
    runpy.run_path(str(ROOT/'app.py'),run_name='__group_open__')
    assert fake.session_state['_page_week']=='Group Assignment'
    # Student has completed through Wrap-Up; can immediately reopen Wednesday.
    fake.session_state['_stage_week']=3
    fake.session_state['_page_week']='Wrap-Up'
    fake.to_click='✓ Wednesday Lab'
    runpy.run_path(str(ROOT/'app.py'),run_name='__back_to_lab__')
    assert fake.session_state['_stage_week']==3
    assert fake.session_state['_page_week']=='Wednesday Lab'
    fake.to_click='→ Wrap-Up'
    runpy.run_path(str(ROOT/'app.py'),run_name='__forward_to_wrap__')
    assert fake.session_state['_page_week']=='Wrap-Up'
    fake.to_click=''
    print('Week 1: group opens immediately, Wednesday revisits without losing unlocked pages')

if __name__=='__main__':main()
