"""Offline data setup. Dataset files are already included; rerunning recreates synthetic data."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.datasets import load_iris, load_wine, load_diabetes

BASE = Path(__file__).resolve().parent / 'data'
BASE.mkdir(exist_ok=True)
rng = np.random.default_rng(3312027)
manifest = {}

def save(name, frame, description, source, kind):
    frame.to_csv(BASE / (name + '.csv'), index=False)
    manifest[name] = dict(description=description, source=source, kind=kind, rows=len(frame), columns=list(frame.columns))

def scores(name, n, initial, gender_map=False):
    hours = np.clip(rng.normal(5.0 if initial=='A' else 6.0, 2.1, n), 0.5, 12)
    attendance = np.clip(rng.normal(86 if initial=='A' else 82, 9, n), 55, 100)
    grade = np.clip(44 + 3.4*hours + .15*attendance + rng.normal(0, 10 if initial=='A' else 13, n), 0, 100)
    track = rng.choice(['Engineering', 'Science', 'Business'],n,p=[.35,.4,.25])
    return pd.DataFrame({'student_id':np.arange(1,n+1),'study_hours':np.round(hours,1),'attendance_pct':np.round(attendance,1),'exam_score':np.round(grade,1),'major':track})

save('student_demo',scores('student_demo',120,'A'),'Classroom A: exam scores, study time, attendance, and major. All fictional.','Generated with fixed random seed', 'simulated')
save('student_assignment',scores('student_assignment',150,'B'),'Classroom B: separate, fictional student sample with different variation.','Generated with fixed random seed', 'simulated')

def purchases(n,label):
  newsletter=rng.choice(['Yes','No'],n,p=[.51,.49] if label=='A' else [.36,.64]);
  p=np.where(newsletter=='Yes',.48 if label=='A' else .39,.19 if label=='A' else .16)
  purchased=np.where(rng.random(n)<p,'Yes','No')
  city=rng.choice(['North','South'],n)
  spent=np.where(purchased=='Yes',rng.gamma(3.1,16,n),0.)
  return pd.DataFrame({'customer_id':np.arange(1,n+1),'newsletter':newsletter,'purchased':purchased,'region':city,'amount_spent':np.round(spent,2)})
save('purchase_demo',purchases(400,'A'),'Fictional customer survey for conditional probability.','Generated with fixed random seed','simulated')
save('purchase_assignment',purchases(480,'B'),'Different fictional customers for the student assignment.','Generated with fixed random seed','simulated')

def before_after(n, effect):
 before=np.clip(rng.normal(63,11,n),25,95)
 after=np.clip(before + rng.normal(effect,5.8,n),25,100)
 return pd.DataFrame({'person_id':np.arange(1,n+1),'before_score':np.round(before,1),'after_score':np.round(after,1),'group':rng.choice(['Group A','Group B'],n)})
save('paired_demo',before_after(38,5),'Fictional before-and-after exam scores; paired by person.','Generated with fixed random seed','simulated')
save('paired_assignment',before_after(42,2),'Different fictional paired scores for independent work.','Generated with fixed random seed','simulated')

def factory(n,offset):
 measurements=np.r_[rng.normal(20.0,0.4,25),rng.normal(20.0+offset,0.45,n-25)]
 return pd.DataFrame({'sample_number':np.arange(1,n+1),'diameter_mm':np.round(measurements,3),'shift':np.where(np.arange(n)%2==0,'Day','Night')})
save('factory_demo',factory(65,0.7),'Illustrative factory measurement series with a baseline then a shift.','Generated with fixed random seed','simulated')
save('factory_assignment',factory(75,-0.5),'Independent factory measurement series, separate from instructor data.','Generated with fixed random seed','simulated')

def bike(n, label):
 temp=rng.uniform(3,34,n); rain=rng.choice([0,1],n,p=[.75,.25]); wind=np.clip(rng.normal(14,5,n),1,35)
 trips=np.maximum(0,200+25*temp-150*rain-8*wind+rng.normal(0,100 if label=='A' else 135,n))
 return pd.DataFrame({'day':np.arange(1,n+1),'temperature_c':np.round(temp,1),'rain':rain,'wind_kmh':np.round(wind,1),'bike_trips':np.round(trips).astype(int)})
save('bike_demo',bike(160,'A'),'Simulated bicycle demand and weather for regression, not observed city data.','Generated with fixed random seed','simulated')
save('bike_assignment',bike(175,'B'),'Separate simulated bicycle demand dataset for student regression.','Generated with fixed random seed','simulated')

iris=load_iris(as_frame=True)
fi=iris.frame.rename(columns={'sepal length (cm)':'sepal_length_cm','sepal width (cm)':'sepal_width_cm','petal length (cm)':'petal_length_cm','petal width (cm)':'petal_width_cm'})
fi['species']=fi['target'].map(dict(enumerate(iris.target_names)))
fi=fi.drop(columns='target')
save('iris_real',fi,'Fisher iris measurements for three observed flower species.','scikit-learn packaged Fisher Iris dataset','real')

wine=load_wine(as_frame=True)
fw=wine.frame.copy().rename(columns={'od280/od315_of_diluted_wines':'phenolic_ratio'})
fw['cultivar']=fw['target'].map({0:'Cultivar A',1:'Cultivar B',2:'Cultivar C'})
fw=fw.drop(columns='target')
save('wine_real',fw,'Real UCI wine chemistry measurements across three cultivars.','UCI Wine Recognition dataset distributed with scikit-learn','real')

diabetes=load_diabetes(as_frame=True)
fd=diabetes.frame.copy()
fd['disease_progression']=diabetes.target
save('diabetes_real',fd,'De-identified real diabetes progression dataset, with standardized feature values.','Diabetes dataset distributed with scikit-learn','real')

(BASE / 'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Created',len(manifest),'CSV datasets')
