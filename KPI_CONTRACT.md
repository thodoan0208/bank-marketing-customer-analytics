# KPI contract
| KPI | Calculation | Population |
|---|---|---|
| Campaign records | COUNT(record_id) | All or filtered records; not unique customers |
| Subscriptions | SUM(subscribed) | All or filtered |
| Subscription rate | subscriptions / records | Same filter context |
| Avg contacts | AVG(campaign) | Retrospective current campaign |
| Median balance | median(balance) | EUR |
| Prior contact share | count(pdays != -1)/records | Historical record-level proxy |
| Precision | TP/(TP+FP) | Held-out; threshold from validation |
| Recall | TP/(TP+FN) | Held-out |
| F1 | harmonic mean of precision and recall | Held-out |
| AP | weighted precision across recall increments | Held-out; prevalence baseline |
| ROC-AUC | ranking discrimination across thresholds | Held-out |
| Brier | mean squared probability error | Held-out, lower better |
| Top decile lift | response in highest score decile / full test response | Retrospective ranking; not incremental uplift |
| Cumulative capture | cumulative observed subscribers / total test subscribers | Held-out ranked records |

Rate totals must be recomputed from counts, not averaged across groups. Use blank when denominator is zero (Power BI DIVIDE). Python classification metrics use zero_division=0. No CAC, profit, ROI or true customer retention can be measured.
