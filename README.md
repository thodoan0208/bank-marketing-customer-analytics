# Bank Marketing Customer Analytics V2
**Tracy Doan | Banking BI · Analytics Engineering · Applied Data Science**

Independent portfolio extension of the 2024 [BankMarketing Power BI exercise](legacy/README.md). This repository preserves the original Power BI and PDF deliverables in `legacy/`, alongside the reproducible 2026 Python, SQL and ML case study. This is historical public-data analysis, not a bank's internal project, a deployed model, or measured marketing impact.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-SQLite-224B70?logo=sqlite&logoColor=white) ![Machine Learning](https://img.shields.io/badge/ML-scikit--learn-168469) ![Tests](https://img.shields.io/badge/Local%20tests-24%2F24-168469) ![Power BI](https://img.shields.io/badge/Power%20BI-design%20specification-E9B949)

| Campaign records | Subscriptions | Response rate | Held-out ROC-AUC |
|:---:|:---:|:---:|:---:|
| **45,211** | **5,289** | **11.70%** | **0.6234** |

![Dashboard preview](assets/dashboard_preview.png)

*Python-generated analytical preview from UCI public data. The Power BI V2 dashboard is a design specification.*

**Explore:** [Data & SQL notebook](notebooks/01_sql_data_quality.ipynb) · [Campaign analytics](notebooks/02_campaign_customer_analytics.ipynb) · [ML evaluation](notebooks/03_leakage_aware_model.ipynb) · [Test log](reports/test_log.txt) · [Vietnamese guide](docs/HUONG_DAN_VI.md)

## 01 · Business problem
Analyze historical term-deposit campaign response, discover descriptive customer and campaign segments, and evaluate whether a pre-contact scoring model can rank response propensity. The analysis is not credit underwriting, causal uplift, or a recommendation to target individuals.

## 02 · Data source and scope
UCI Bank Marketing, **bank-full.csv**, 45,211 rows and 16 predictors plus binary target. Historical telephone campaigns of a Portuguese bank. Source records, not confirmed unique customers: no customer identifier or reliable full timestamp provided. Source order is documented as date-ordered; month is only month-of-year. The data is publicly available, not synthetic or sourced from the author's employer.

**Attribution:** Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306. [Dataset page](https://archive.ics.uci.edu/dataset/222/bank+marketing) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original CSV included unmodified; derived data adds record IDs, segments, metrics, and predictions. Original source documentation included. See [dataset provenance](data/README.md).

## 03 · Architecture
```mermaid
flowchart LR
 A[UCI public CSV] --> B[Python ingestion + QA]
 B --> C[SQLite warehouse]
 C --> D[SQL analytical marts]
 D --> E[Descriptive BI]
 B --> F[Ordered split]
 F --> G[Train-only preprocessing]
 G --> H[Validation comparison + threshold]
 H --> I[Untouched test evaluation]
 I --> J[Score deciles + subgroup audit]
 E --> K[Power BI specification]
 J --> K
```
[Data dictionary](docs/DATA_DICTIONARY.md) · [KPI contract](docs/KPI_CONTRACT.md)

## 04 · Data quality and business exploration
No blank cells; unknown category labels and pdays=-1 are preserved. Generated record_id represents row order, not identity. Full-data SQL reconciles 45,211 records and 5,289 subscriptions. No exact duplicate rows detected. 24 automated tests pass; see reports/test_log.txt.

| Historical KPI | Result |
|---|---:|
| Campaign records | 45,211 |
| Subscribed records | 5,289 |
| Subscription rate | 11.70% |
| Average current-campaign contacts | 2.76 |
| Median yearly balance (EUR) | 448 |
| Previously contacted record share | 18.26% |

Recorded channel response: cellular 14.92%, telephone 13.42%, unknown 4.07%. Records with one contact show 14.60% response; seven or more show 5.25%. These are retrospective associations, affected by campaign selection and stopping rules. Chi-square tests and Cramer's V are exploratory; repeated records, if any, may violate independence. No claim of treatment effects.

## 05 · Modeling and validation
- Prediction point: before current campaign contact sequence. Exclude duration, contact, day, month, campaign count, ID and target. Include prior campaign data only as plausibly historical; verify feature availability before real use.
- Ordered 60% train / 20% validation / 20% test. No shuffling; original chronology proxy, not verified time-series dates or disjoint customer split.
- Fit StandardScaler and OneHotEncoder only on training data inside each model pipeline.
- Compare Logistic Regression, Random Forest and histogram gradient boosting. Select via validation average precision (AP), then select threshold by validation max F1. No tuning on test.
- Compare held-out performance against fixed training prevalence baseline. Report AP, ROC-AUC, Brier score, precision, recall, F1, confusion counts. Age subgroup audit is descriptive; not evidence of fairness.

## 06 · Model results
| Validation model | Average precision | ROC-AUC |
|---|---:|---:|
| Random Forest | 0.1743 | 0.6059 |
| Logistic Regression | 0.1661 | 0.6133 |
| Histogram Gradient Boosting | 0.1540 | 0.6025 |

Selected Random Forest. Held-out set 9,043 records, 2,856 subscriptions.

| Test metric | Result |
|---|---:|
| Average precision | 0.4011 (baseline 0.3158) |
| ROC-AUC | 0.6234 |
| Precision | 39.96% |
| Recall | 65.20% |
| F1 | 0.4955 |
| Brier score | 0.2757 |
| Top-decile response rate | 44.31% |
| Top-decile lift vs full test prevalence | 1.40× |

Test response prevalence is 31.58%, vs 5.04% in train and 11.79% in validation. This shift is substantial; absolute scores are not reliable calibrated probabilities. Threshold 0.061245 is an illustrative validation F1 threshold, not a business-approved cutoff. The baseline uses the training mean score; at threshold 0.5 it predicts no positive records. No revenue lift, cost saving or causal business impact is measured. Report files include exact estimates and subgroup metrics.

## 07 · Visualization
See [Power BI blueprint](powerbi/DASHBOARD_SPEC.md) and [DAX specification](powerbi/measures.dax). A V2 PBIX is not included; DAX is not tested in Power BI Desktop. The separate 2024 [Power BI file](legacy/Dashboardbankmarketing.pbix) and [PDF report](legacy/Dashboardbankmarketing.pdf) are preserved as legacy work.

## 08 · Recommendations and limitations
- Investigate unknown channel labels and capture stable customer identifiers, timestamps, consent and intended scoring point.
- Test whether changing contact frequency improves response using a randomized study; historical association alone cannot justify reducing contacts.
- Reassess model calibration under distribution shift, test with a clean prospective sample, measure economic and operational constraints, and review privacy/fairness before using any scores.
- No customer identity linkage, verified campaign cost, randomized intervention, demographic fairness validation, or deployment. Do not use this prototype to make decisions about real people. Age subgroup differences warrant investigation; they do not prove discrimination or fairness.

## 09 · Reproduce
Tested locally on Python 3.12 with package versions pinned in requirements.txt. From project root:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.pipeline
python -m src.model
python -m src.analyze
python -m unittest discover -v
python -m src.build_notebooks
```
The three notebooks contain executed Python cell outputs produced locally (not a hosted Jupyter or Colab kernel). [Vietnamese step-by-step guide](docs/HUONG_DAN_VI.md).

## 10 · Repository structure
| Path | Purpose |
|---|---|
| data/raw | UCI source CSV and source documentation |
| data/processed | SQL marts and held-out predictions |
| sql | SQLite schema & views |
| src | Ingestion, modeling, analysis, notebook build |
| tests | 24 automated quality and model reconciliation checks |
| notebooks | 3 guided runnable notebooks |
| reports | Actual KPI, association, model and quality evidence |
| assets | Python-generated dashboard preview |
| powerbi | DAX and four-page dashboard layout |
| docs | KPI dictionary, source scope, Vietnamese instructions |

| legacy | Original 2024 Power BI file, PDF and earlier dataset |
