# Power BI • Bank Marketing Analytics
Use navy #123047, emerald #178569, white/light canvas. The included PNG is Python-generated, not a PBIX.

## Import and model
Import data/processed/record_metrics.csv and test_predictions.csv via Text/CSV. Both are one row per source record (the test file covers only the last ordered split); no customer identifier. For simplicity keep the tables disconnected and use separate page-specific slicers. Import reports/validation_models.csv, test_metrics.csv and decile_lift.csv as disconnected fixed report tables. Do not relate aggregate tables to facts. Set record_id, age, campaign, subscribed, actual and prediction to whole number; probabilities / rates to decimal; balance in EUR. Month is month-of-year across the dataset, not a dated timeline; sort month by month_number. Sort decile ascending.

Create each measure from measures.dax, one at a time. Percentage format for proportions, decimal for lift. Use dynamic measures instead of averaging aggregated rates. Clearly label test-only estimates and static results; don't filter the decile lift card by decile.

| Page | Visuals |
|---|---|
| Executive | Campaign Records, Subscriptions, Subscription Rate, Average Contacts; bars by recorded contact; month-of-year columns |
| Customer and campaign | age_band and balance_band matrix (counts and rate); contact_band bar; poutcome bar; slicers job, age_band, housing. Note campaign contact count is retrospective. |
| Model evaluation | validation AP comparison; selected-test metrics table with baseline; cards Precision, Recall, F1; confusion matrix actual vs prediction; labels fixed threshold |
| Targeting simulation | decile and response rate bars, top-decile lift card, age-band audit table; explicit retrospective simulation, not targeting recommendation or causal uplift. |

Reconcile unfiltered cards to reports/business_kpis.csv, test_metrics.csv and decile_lift.csv; verify subgroup denominators, unknown labels, filtered counts. Include a data-source attribution and no real impact claim. Save .pbix only after executing your own Power BI validation. DAX has not been run in Power BI Desktop.
