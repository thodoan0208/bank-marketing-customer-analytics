import hashlib,unittest
import numpy as np,pandas as pd
from src.pipeline import load,connect,P,R,RAW
from src.model import split,FEATURES,target,threshold,scores
class TestBank(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    cls.d=load();cls.m=pd.read_csv(P/'record_metrics.csv');cls.con=connect()
    cls.pred=pd.read_csv(P/'test_predictions.csv'); cls.tr,cls.va,cls.te=split(cls.d)
 @classmethod
 def tearDownClass(cls):cls.con.close()
 def test_01_rows(self):self.assertEqual(len(self.d),45211)
 def test_02_fields(self):self.assertEqual(len(self.d.columns),18)
 def test_03_keys(self):self.assertTrue(self.d.record_id.is_unique)
 def test_04_nulls(self):self.assertEqual(int(self.d.isna().sum().sum()),0)
 def test_05_target(self):self.assertEqual(set(self.d.y),{'yes','no'})
 def test_06_subscriptions(self):self.assertEqual(int(target(self.d).sum()),5289)
 def test_07_nonnegative(self):self.assertTrue((self.d.duration>=0).all() and (self.d.campaign>=1).all())
 def test_08_pdays(self):self.assertTrue((self.d.pdays>=-1).all())
 def test_09_SQL_recon(self):self.assertEqual(self.con.execute('select sum(subscribed) from record_metrics').fetchone()[0],5289)
 def test_10_mart_rows(self):self.assertEqual(len(self.m),len(self.d))
 def test_11_channels(self):
    x=pd.read_csv(P/'channel_summary.csv');self.assertEqual(x.records.sum(),len(self.d));self.assertEqual(x.subscriptions.sum(),5289)
 def test_12_segments(self):
    x=pd.read_csv(P/'segment_summary.csv');self.assertEqual(x.records.sum(),len(self.d));self.assertEqual(x.subscriptions.sum(),5289)
 def test_13_month(self):self.assertEqual(pd.read_csv(P/'month_summary.csv').records.sum(),len(self.d))
 def test_14_splits(self):
    self.assertLess(self.tr.record_id.max(),self.va.record_id.min());self.assertLess(self.va.record_id.max(),self.te.record_id.min());self.assertEqual(sum(map(len,[self.tr,self.va,self.te])),len(self.d))
 def test_15_no_leak_features(self):self.assertFalse(set(FEATURES)&{'y','duration','campaign','day','month','contact','record_id','subscribed'})
 def test_16_prediction_scope(self):self.assertEqual(set(self.pred.record_id),set(self.te.record_id));self.assertTrue(self.pred.record_id.is_unique)
 def test_17_probability_bounds(self):self.assertTrue(self.pred.probability.between(0,1).all())
 def test_18_prediction_truth(self):
    x=self.pred.merge(self.te[['record_id','y']],on='record_id');self.assertTrue((x.actual==x.y.eq('yes').astype(int)).all())
 def test_19_threshold(self):self.assertTrue((self.pred.prediction==self.pred.probability.ge(self.pred.threshold)).all())
 def test_20_lift_recon(self):
    x=pd.read_csv(R/'decile_lift.csv');self.assertEqual(x.records.sum(),len(self.te));self.assertEqual(x.subscriptions.sum(),self.pred.actual.sum());self.assertAlmostEqual(x.cumulative_capture.iloc[-1],1)
 def test_21_model_recon(self):
    x=pd.read_csv(R/'test_metrics.csv').iloc[1];s=scores(self.pred.actual,self.pred.probability,x.threshold);self.assertAlmostEqual(s['ap'],x.ap);self.assertEqual(s['tp'],x.tp)
 def test_22_validation_selection(self):
    import json
    x=pd.read_csv(R/'validation_models.csv');cfg=json.loads((R/'model_config.json').read_text());self.assertEqual(x.loc[x.ap.idxmax(),'model'],cfg['selected_model']);self.assertAlmostEqual(x.iloc[0].threshold,cfg['threshold'])
 def test_23_threshold_toy(self):self.assertAlmostEqual(threshold(np.array([0,0,1,1]),np.array([.1,.2,.7,.9])),.7)
 def test_24_audit(self):self.assertEqual(pd.read_csv(R/'age_group_audit.csv').n.sum(),len(self.te))
if __name__=='__main__':unittest.main()
