"""Offline selector and view smoke checks, including all classroom Bayes questions."""
import sys,runpy
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'tests'))
from smoke_ui_offline import FakeStreamlit
fake=FakeStreamlit()
sys.modules['streamlit']=fake
cases=[]
for view,scenarios in [
 ('Wednesday Lab',['Revision workshop and exam results','Tutoring sessions and course results','Practice quiz and examination']),
 ('Group Assignment',['Study group and examination','Review video and examination','Tutorial attendance and assessment'])
]:
 for scenario in scenarios:
  fake.week=4;fake.nav=view
  fake.overrides={'Choose a classroom example':scenario}
  runpy.run_path(str(BASE/'app.py'),run_name='__v5_bayes_'+str(len(cases))+'__')
  cases.append((view,scenario))
for view,scenarios in [
 ('Wednesday Lab',['Examination scores','Manufactured item lengths']),
 ('Group Assignment',['Packaging weights','Daily temperature model'])
]:
 for scenario in scenarios:
  fake.week=6;fake.nav=view
  fake.overrides={'Select the problem':scenario}
  runpy.run_path(str(BASE/'app.py'),run_name='__v5_normal_'+str(len(cases))+'__')
  cases.append((view,scenario))
print('V5 alternate-scenario screens passed:',len(cases))
