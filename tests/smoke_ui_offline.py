"""Runs app pages using a small Streamlit interface stub when Streamlit is unavailable.
Not a replacement for real-browser testing; catches Python path and widget default errors.
"""
import sys,runpy,types
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

class Context:
    def __init__(self,delegate):self.delegate=delegate
    def __enter__(self):return self.delegate
    def __exit__(self,*a):return False
    def __getattr__(self,x):return getattr(self.delegate,x)

class FakeStreamlit(types.ModuleType):
    def __init__(self):
        super().__init__('streamlit');self.session_state={};self.week=1;self.nav='Today’s Class';self.overrides={};self.sidebar=FakeSidebar(self)
    def __getattr__(self,attr):
        if attr in ('expander','container'):return lambda *a,**k:Context(self)
        if attr in ('tabs',):return lambda titles,*a,**k:[Context(self) for _ in titles]
        if attr in ('columns',):return lambda n,*a,**k:[Context(self) for _ in range(n if isinstance(n,int) else len(n))]
        if attr in ('selectbox',):
            def s(label,options,*a,**k):
                arr=list(options)
                return self.overrides.get(label,arr[k.get('index',0)]) if self.overrides.get(label) in arr else arr[k.get('index',0)]
            return s
        if attr in ('radio',):return lambda label,options,*a,**k:self.overrides.get(label,list(options)[0]) if self.overrides.get(label) in list(options) else list(options)[0]
        if attr in ('number_input',):return lambda label,*a,**k:k.get('value',a[2] if len(a)>2 else (a[0] if a else 0))
        if attr in ('slider',):return lambda label,*a,**k:k.get('value',a[2] if len(a)>2 else a[0])
        if attr in ('checkbox',):return lambda label,*a,**k:k.get('value',False)
        if attr in ('multiselect',):return lambda label,options,*a,**k:k.get('default',list(options)[:1])
        if attr in ('text_input','text_area'):return lambda *a,**k:k.get('value',a[1] if len(a)>1 else '')
        if attr in ('select_slider',):return lambda label,*a,**k:k.get('value',list(k.get('options',a[0] if a else []))[0])
        if attr in ('file_uploader',):return lambda *a,**k:None
        if attr in ('button',):return lambda *a,**k:False
        if attr in ('download_button',):return lambda *a,**k:True
        if attr in ('stop',):return lambda *a,**k:None
        if attr in ('rerun',):return lambda *a,**k:None
        if attr=='error':return lambda *a,**k:(_ for _ in ()).throw(AssertionError(str(a)))
        if attr in ('progress','set_page_config','markdown','title','subheader','caption','write','info','success','warning','dataframe','metric','latex','pyplot','divider'):return lambda *a,**k:None
        raise AttributeError(attr)

class FakeSidebar:
    def __init__(self,owner):self.owner=owner
    def __enter__(self):return self.owner
    def __exit__(self,*a):return False
    def __getattr__(self,attr):
        if attr=='selectbox':return lambda label,*a,**k:self.owner.week if 'week' in label.lower() else (self.owner.nav if self.owner.nav in ('Learning Library','Exam Practice') else 'Class sequence')
        if attr=='radio':return lambda *a,**k:self.owner.nav
        if attr in ('title','caption','divider','markdown','progress'):return lambda *a,**k:None
        raise AttributeError(attr)

if __name__=='__main__':
    import matplotlib
    matplotlib.use('Agg')
    fake=FakeStreamlit();sys.modules['streamlit']=fake
    screens=[]
    for week in range(1,16):
        for nav in ['Today’s Class','Wednesday Lab','What We Learned Today','Wrap-Up','Group Assignment','Learning Library']:
            fake.week=week;fake.nav=nav
            fake.session_state['_previous_week']=week
            fake.session_state['_stage_week']={'Today’s Class':0,'Wednesday Lab':1,'What We Learned Today':2,'Wrap-Up':3,'Group Assignment':3}.get(nav,0)
            fake.session_state['_page_week']=nav
            try:
                runpy.run_path(str(ROOT/'app.py'),run_name=f'__smoke_week_{week}_{nav.replace(" ", "_")}')
                screens.append((week,nav))
            except Exception as exc:
                raise RuntimeError(f'Failure Week {week}, {nav}: {type(exc).__name__} {exc}') from exc
    fake.week=8;fake.nav='Exam Practice';fake.session_state['_previous_week']=8;fake.session_state['_page_week']='Today’s Class';runpy.run_path(str(ROOT/'app.py'),run_name='__exam_smoke__')
    for chart_name in ['Histogram','Boxplot','Bar chart','Pie chart','Scatterplot','Boxplots by category','Average by category']:
        fake.overrides={'Select the type of figure':chart_name}
        fake.week=1;fake.nav='Wednesday Lab';fake.session_state['_page_week']='Wednesday Lab';fake.session_state['_stage_week']=1
        runpy.run_path(str(ROOT/'app.py'),run_name=f'__chart_smoke_{chart_name.replace(" ", "_")}')
    fake.overrides={'Which design are you analyzing?':'Independent: compare two different groups'}
    fake.week=11;fake.nav='Wednesday Lab';fake.session_state['_page_week']='Wednesday Lab';fake.session_state['_stage_week']=1
    runpy.run_path(str(ROOT/'app.py'),run_name='__welch_smoke__')
    fake.overrides={'Choose the activity':'Part B: Statistical quality control'}
    fake.week=14;fake.nav='Wednesday Lab';fake.session_state['_page_week']='Wednesday Lab';fake.session_state['_stage_week']=1
    runpy.run_path(str(ROOT/'app.py'),run_name='__control_smoke__')
    fake.overrides={'Built-in dataset or your own file':'wine_real'}
    fake.week=14;fake.nav='Wednesday Lab';fake.session_state['_page_week']='Wednesday Lab';fake.session_state['_stage_week']=1
    runpy.run_path(str(ROOT/'app.py'),run_name='__wine_anova_smoke__')
    alternate_cases=[(1,'wine_real'),(2,'wine_real'),(6,'iris_real'),(7,'wine_real'),(9,'iris_real'),(10,'wine_real'),(11,'iris_real'),(12,'student_demo'),(13,'wine_real'),(14,'wine_real')]
    for week,name in alternate_cases:
        fake.week=week;fake.nav='Wednesday Lab';fake.session_state['_page_week']='Wednesday Lab';fake.session_state['_stage_week']=1
        fake.overrides={'Built-in dataset or your own file':name}
        if week==11:fake.overrides['Which design are you analyzing?']='Independent: compare two different groups'
        runpy.run_path(str(ROOT/'app.py'),run_name=f'__alternate_data_w{week}_{name}__')
    print('Offline interface smoke screens passed:',len(screens)+1+7+3+len(alternate_cases))
