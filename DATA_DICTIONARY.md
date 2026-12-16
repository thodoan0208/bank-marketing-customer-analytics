# Data dictionary
Source grain: one dataset record with current campaign information and previous campaign history. No unique customer or full date.
| Field | Meaning | ML feature? |
|---|---|---|
| age, job, marital, education | Demographic descriptors | Yes, exploratory only |
| default | Has credit in default | Yes |
| balance | Average yearly balance in EUR; can be negative | Yes |
| housing, loan | Housing and personal loan flags | Yes |
| contact | Recorded contact channel (including unknown) | No |
| day, month | Day of month and month of last contact | No |
| duration | Last contact duration in seconds | No, unavailable before contact |
| campaign | Number of current campaign contacts including last contact | No |
| pdays | Days since previous campaign; -1 means not contacted | Yes |
| previous | Number of contacts before current campaign | Yes |
| poutcome | Previous campaign outcome (unknown allowed) | Yes |
| y | Term deposit subscription yes/no | Target |
| record_id | Added sequential row number | No |

Derived record_metrics adds subscribed (0/1), age_band, balance_band, contact_band, prior_contact, month_number. Aggregate marts: channel_summary, month_summary, contact_summary, segment_summary and prior_summary (one row per grouping; fields records, subscriptions, subscription_rate; channel adds avg_contacts). test_predictions: held-out row_id (record_id), actual, probability (uncalibrated score), binary prediction, age_band, threshold, rank, decile. Deciles use deterministic score descending then record_id; decile 1 is highest; no real targeting.
