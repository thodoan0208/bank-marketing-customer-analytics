CREATE VIEW record_metrics AS
SELECT *, CASE WHEN y='yes' THEN 1 ELSE 0 END AS subscribed,
CASE WHEN age<30 THEN '18-29' WHEN age<45 THEN '30-44' WHEN age<60 THEN '45-59' ELSE '60+' END AS age_band,
CASE WHEN balance<0 THEN 'Negative' WHEN balance<1000 THEN '0-999' WHEN balance<5000 THEN '1000-4999' ELSE '5000+' END AS balance_band,
CASE WHEN campaign=1 THEN '1' WHEN campaign<=3 THEN '2-3' WHEN campaign<=6 THEN '4-6' ELSE '7+' END AS contact_band,
CASE WHEN pdays=-1 THEN 'Not previously contacted' ELSE 'Previously contacted' END AS prior_contact,
CASE month WHEN 'jan' THEN 1 WHEN 'feb' THEN 2 WHEN 'mar' THEN 3 WHEN 'apr' THEN 4 WHEN 'may' THEN 5 WHEN 'jun' THEN 6 WHEN 'jul' THEN 7 WHEN 'aug' THEN 8 WHEN 'sep' THEN 9 WHEN 'oct' THEN 10 WHEN 'nov' THEN 11 WHEN 'dec' THEN 12 END AS month_number
FROM campaign_records;
CREATE VIEW channel_summary AS SELECT contact,COUNT(*) records,SUM(subscribed) subscriptions,AVG(1.0*subscribed) subscription_rate,AVG(1.0*campaign) avg_contacts FROM record_metrics GROUP BY contact;
CREATE VIEW month_summary AS SELECT month,month_number,COUNT(*) records,SUM(subscribed) subscriptions,AVG(1.0*subscribed) subscription_rate FROM record_metrics GROUP BY month,month_number ORDER BY month_number;
CREATE VIEW contact_summary AS SELECT contact_band,COUNT(*) records,SUM(subscribed) subscriptions,AVG(1.0*subscribed) subscription_rate FROM record_metrics GROUP BY contact_band;
CREATE VIEW segment_summary AS SELECT age_band,balance_band,COUNT(*) records,SUM(subscribed) subscriptions,AVG(1.0*subscribed) subscription_rate FROM record_metrics GROUP BY age_band,balance_band;
CREATE VIEW prior_summary AS SELECT prior_contact,poutcome,COUNT(*) records,SUM(subscribed) subscriptions,AVG(1.0*subscribed) subscription_rate FROM record_metrics GROUP BY prior_contact,poutcome;
