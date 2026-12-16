"""Build reproducible notebooks with stdout from locally executed Python cells."""
import json,io,contextlib
from src.pipeline import ROOT
SETUP="""from pathlib import Path
import sys, os
root = next((p for p in [Path.cwd(),Path.cwd().parent,Path('/content/bank_marketing_v2')] if (p/'src/pipeline.py').exists()),None)
assert root is not None, 'Extract project and change into its root first'
os.chdir(root)
sys.path.insert(0,str(root))
import pandas as pd
from src.pipeline import load, connect, P, R
"""
BOOKS=[
('01_sql_data_quality',[('md','# Bank marketing: source data and SQLite warehouse\nPublic dataset from UCI. Run pipeline before using the notebooks.'),('code',SETUP),('code',"""d=load()
print(d.shape)
print(d.head(3).to_string(index=False))
print(d.y.value_counts().to_string())
print(d.isna().sum().to_string())
"""),('code',"""with connect() as c:
    a=pd.read_sql_query('SELECT contact, COUNT(*) AS n, SUM(subscribed) AS positives FROM record_metrics GROUP BY contact',c)
print(a.to_string(index=False))
assert a.n.sum()==len(d)
assert a.positives.sum()==d.y.eq('yes').sum()
""")]),
('02_campaign_customer_analytics',[('md','# Campaign and customer analytics\nRows are campaign records, not verified unique customers. Associations are not causal.'),('code',SETUP),('code',"""print(pd.read_csv(R/'business_kpis.csv').to_string(index=False))
print(pd.read_csv(P/'contact_summary.csv').to_string(index=False))
print(pd.read_csv(P/'segment_summary.csv').to_string(index=False))
"""),('code',"""from scipy.stats import chi2_contingency
m=pd.read_csv(P/'record_metrics.csv')
table=pd.crosstab(m.contact,m.subscribed)
chi,p,dof,exp=chi2_contingency(table)
print(table.to_string())
print('chi square',chi,'p',p,'minimum expected',exp.min())
print('Association, not a treatment effect; possible dependent observations.')
""")]),
('03_leakage_aware_model',[('md','# Prediction and model evaluation\nSource-order train/validation/test; no campaign count, duration, channel or current contact timing used. Results already trained by src.model.'),('code',SETUP),('code',"""from src.model import FEATURES,split
d=load()
tr,va,te=split(d)
assert tr.record_id.max()<va.record_id.min()<te.record_id.min()
print('Features:',FEATURES)
print(pd.read_csv(R/'split_summary.csv').to_string(index=False))
"""),('code',"""print(pd.read_csv(R/'validation_models.csv').to_string(index=False))
print(pd.read_csv(R/'test_metrics.csv').to_string(index=False))
print(pd.read_csv(R/'decile_lift.csv').to_string(index=False))
print(pd.read_csv(R/'age_group_audit.csv').to_string(index=False))
"""),('code',"""from sklearn.metrics import average_precision_score
p=pd.read_csv(P/'test_predictions.csv')
assert set(p.record_id)==set(te.record_id)
print('Independent test AP:',average_precision_score(p.actual,p.probability))
""")])]
def main():
 for name,cells in BOOKS:
    ns={'__name__':'__notebook__'};out=[];count=0
    for k,s in cells:
       if k=='md':out.append(dict(cell_type='markdown',metadata={},source=s.splitlines(keepends=True)))
       else:
          count+=1;b=io.StringIO()
          with contextlib.redirect_stdout(b):exec(compile(s,name,'exec'),ns)
          out.append(dict(cell_type='code',metadata={},execution_count=count,source=s.splitlines(keepends=True),outputs=[dict(output_type='stream',name='stdout',text=b.getvalue().splitlines(keepends=True))] if b.getvalue() else []))
    (ROOT/'notebooks'/f'{name}.ipynb').write_text(json.dumps(dict(cells=out,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},nbformat=4,nbformat_minor=4),indent=1))
    print(name,'PASS',count,'code cells')
if __name__=='__main__':main()
