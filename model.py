import json, platform
import numpy as np,pandas as pd, sklearn, scipy, matplotlib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier,HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score,roc_auc_score,precision_recall_curve,precision_score,recall_score,f1_score,balanced_accuracy_score,confusion_matrix,brier_score_loss
from src.pipeline import ROOT,P,R,load
SEED=42
# Use only attributes plausibly known before the current contact sequence.
# No duration, campaign, day, month, contact, record_id, target proxies.
NUM=['age','balance','pdays','previous']
CAT=['job','marital','education','default','housing','loan','poutcome']
FEATURES=NUM+CAT
def split(d):
    n=len(d);return d.iloc[:int(n*.6)].copy(),d.iloc[int(n*.6):int(n*.8)].copy(),d.iloc[int(n*.8):].copy()
def build(est):
    pre=ColumnTransformer([('num',StandardScaler(),NUM),('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),CAT)])
    return Pipeline([('prepare',pre),('model',est)])
def scores(y,p,t):
    z=(p>=t).astype(int); tn,fp,fn,tp=confusion_matrix(y,z,labels=[0,1]).ravel()
    return dict(ap=average_precision_score(y,p),roc_auc=roc_auc_score(y,p),brier=brier_score_loss(y,p),precision=precision_score(y,z,zero_division=0),recall=recall_score(y,z,zero_division=0),f1=f1_score(y,z,zero_division=0),balanced_accuracy=balanced_accuracy_score(y,z),threshold=t,tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))
def threshold(y,p):
    pr,re,ts=precision_recall_curve(y,p)
    f=np.divide(2*pr[:-1]*re[:-1],pr[:-1]+re[:-1],out=np.zeros_like(ts),where=(pr[:-1]+re[:-1])>0)
    return float(ts[np.argmax(f)])
def target(d):return d.y.eq('yes').astype(int)
def main():
    d=load();tr,va,te=split(d)
    models={'Logistic Regression':LogisticRegression(max_iter=800,random_state=SEED),'Random Forest':RandomForestClassifier(n_estimators=140,min_samples_leaf=10,n_jobs=2,random_state=SEED),'Histogram Gradient Boosting':HistGradientBoostingClassifier(max_iter=120,max_leaf_nodes=15,l2_regularization=1,random_state=SEED)}
    fitted={};vals=[]
    for name,est in models.items():
        m=build(est).fit(tr[FEATURES],target(tr));p=m.predict_proba(va[FEATURES])[:,1];t=threshold(target(va),p)
        vals.append(dict(model=name,**scores(target(va),p,t)));fitted[name]=(m,t)
    val=pd.DataFrame(vals).sort_values('ap',ascending=False);val.to_csv(R/'validation_models.csv',index=False)
    selected=val.iloc[0].model;m,t=fitted[selected]
    y=target(te).to_numpy();p=m.predict_proba(te[FEATURES])[:,1];pred=(p>=t).astype(int)
    baseline=np.full(len(te),target(tr).mean())
    out=pd.DataFrame([dict(model='Training prevalence baseline',**scores(y,baseline,.5)),dict(model=selected,**scores(y,p,t))]);out.to_csv(R/'test_metrics.csv',index=False)
    sc=pd.DataFrame({'record_id':te.record_id,'actual':y,'probability':p,'prediction':pred,'age_band':pd.cut(te.age,[0,29,44,59,120],labels=['18-29','30-44','45-59','60+']).astype(str),'threshold':t})
    sc=sc.sort_values(['probability','record_id'],ascending=[False,True]).reset_index(drop=True)
    sc['rank']=np.arange(1,len(sc)+1);sc['decile']=np.minimum(10,((sc['rank']-1)*10//len(sc))+1)
    sc.to_csv(P/'test_predictions.csv',index=False)
    dec=sc.groupby('decile').agg(records=('actual','size'),subscriptions=('actual','sum'),mean_score=('probability','mean')).reset_index();dec['response_rate']=dec.subscriptions/dec.records;dec['lift']=dec.response_rate/y.mean();dec['cumulative_capture']=dec.subscriptions.cumsum()/y.sum();dec.to_csv(R/'decile_lift.csv',index=False)
    audit=[]
    for g,s in sc.groupby('age_band'):
        audit.append({'age_band':g,'n':len(s),'positives':int(s.actual.sum()),'actual_rate':s.actual.mean(),'predicted_positive_rate':s.prediction.mean(),'precision':precision_score(s.actual,s.prediction,zero_division=0),'recall':recall_score(s.actual,s.prediction,zero_division=0)})
    pd.DataFrame(audit).to_csv(R/'age_group_audit.csv',index=False)
    pd.DataFrame([{'split':n,'first_id':int(s.record_id.min()),'last_id':int(s.record_id.max()),'records':len(s),'subscriptions':int(target(s).sum()),'rate':target(s).mean()} for n,s in [('train',tr),('validation',va),('test',te)]]).to_csv(R/'split_summary.csv',index=False)
    (R/'model_config.json').write_text(json.dumps({'selected_model':selected,'threshold':t,'features':FEATURES,'selection':'validation average precision; threshold validation max F1; untouched ordered test','seed':SEED,'versions':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__}},indent=2))
    print(val[['model','ap','roc_auc','f1']]);print(out.to_string(index=False));print(dec.head(1).to_string(index=False))
if __name__=='__main__':main()
