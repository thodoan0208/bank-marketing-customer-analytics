from src.pipeline import ROOT,P,R
import pandas as pd,numpy as np
from scipy.stats import chi2_contingency
from sklearn.metrics import precision_recall_curve,roc_curve
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    d=pd.read_csv(P/'record_metrics.csv');p=pd.read_csv(P/'test_predictions.csv')
    k=pd.DataFrame([('Campaign records',len(d)),('Subscriptions',d.subscribed.sum()),('Subscription rate',d.subscribed.mean()),('Avg current-campaign contacts',d.campaign.mean()),('Median balance EUR',d.balance.median()),('Previously contacted record share',d.pdays.ne(-1).mean())],columns=['metric','value']);k.to_csv(R/'business_kpis.csv',index=False)
    tests=[]
    for col in ['contact','contact_band','poutcome','age_band']:
        tbl=pd.crosstab(d[col],d.subscribed);chi,pv,df,expected=chi2_contingency(tbl)
        tests.append(dict(variable=col,chi2=chi,p_value=pv,dof=df,cramers_v=np.sqrt(chi/(len(d)*min(tbl.shape[0]-1,tbl.shape[1]-1))),min_expected=expected.min()))
    pd.DataFrame(tests).to_csv(R/'association_tests.csv',index=False)
    fig,ax=plt.subplots(2,2,figsize=(13,8),layout='constrained');fig.patch.set_facecolor('#eef3f5');fig.suptitle('BANK MARKETING | Public UCI data & held-out model evaluation',fontsize=17,fontweight='bold',color='#123047')
    a=pd.read_csv(P/'channel_summary.csv');ax[0,0].bar(a.contact,a.subscription_rate*100,color='#178569');ax[0,0].set(title='Response by recorded channel',ylabel='% subscribed')
    b=pd.read_csv(P/'contact_summary.csv');ax[0,1].bar(b.contact_band,b.subscription_rate*100,color='#275677');ax[0,1].set(title='Response by contact count (descriptive)',ylabel='% subscribed')
    pr,re,_=precision_recall_curve(p.actual,p.probability);ax[1,0].plot(re,pr,color='#178569');ax[1,0].axhline(p.actual.mean(),ls='--',color='#63798a',label='Test prevalence');ax[1,0].set(title='Held-out precision–recall',xlabel='Recall',ylabel='Precision');ax[1,0].legend()
    dec=pd.read_csv(R/'decile_lift.csv');ax[1,1].bar(dec.decile,dec.lift,color='#178569');ax[1,1].axhline(1,ls='--',color='#63798a');ax[1,1].set(title='Held-out response lift by score decile',xlabel='Decile (1 = highest score)',ylabel='Lift vs overall test rate',xticks=range(1,11))
    for a in ax.ravel():a.spines[['right','top']].set_visible(False);a.grid(axis='y',alpha=.15)
    fig.savefig(ROOT/'assets/dashboard_preview.png',dpi=150);plt.close(fig)
    print(k.to_string(index=False))
if __name__=='__main__':main()
