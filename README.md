# SaaS Product Analytics & Churn Prediction

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Machine Learning](https://img.shields.io/badge/ML-LightGBM%20%7C%20XGBoost-2E8B57?style=for-the-badge)
![SHAP](https://img.shields.io/badge/Explainability-SHAP-7C8CFF?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-2E8B57?style=for-the-badge)

---

## 1. Project Overview

**SaaS Product Analytics & Churn Prediction** is an end-to-end B2B SaaS analytics and Data Science project designed to simulate how a Data Analyst / Data Scientist supports Customer Success, Product, Revenue, and Retention teams.

The project transforms a relational SaaS dataset into:

- A validated DuckDB analytical warehouse
- Leakage-safe account-month features
- A 30-day forward churn prediction target
- Chronological train / validation / test datasets
- XGBoost and LightGBM churn models
- SHAP-based model explainability
- Account-level churn probabilities
- Revenue-weighted churn prioritization
- Power BI consumption marts
- A five-page decision-support dashboard

The full analytical lifecycle is:

```text
Synthetic Dataset Engineering
        ↓
Raw Parquet Data
        ↓
SQL / DuckDB Warehouse
        ↓
Point-in-Time Feature Engineering
        ↓
30-Day Forward Churn Label
        ↓
Temporal Train / Validation / Test
        ↓
XGBoost + LightGBM
        ↓
Champion Model Selection
        ↓
Threshold Selection
        ↓
Future Holdout Evaluation
        ↓
SHAP Explainability
        ↓
Account Churn Scoring
        ↓
Power BI BI Marts
        ↓
Retention Decision Support
```

> **Important:** This is a portfolio Data Science project, not a production churn-management platform. The dataset is synthetic, and model performance should not be interpreted as expected performance on real SaaS customer data.

---

## 2. Business Problem

B2B SaaS businesses need to continuously monitor customer health and retention risk.

Customer Success teams usually cannot contact every customer with the same level of intensity. They need a repeatable way to answer questions such as:

- Which accounts are most likely to churn in the near future?
- Which customers show declining product adoption?
- Which accounts have billing or support friction?
- Which plans or customer segments show elevated churn?
- How much recurring revenue is exposed to churn risk?
- Which customers should Customer Success prioritize first?
- Which model features contribute most strongly to churn predictions?
- How can retention actions be prioritized under limited operational capacity?

This project addresses those questions through one analytical pipeline and one decision-support dashboard.

### Core prediction question

> **At each month-end snapshot, which currently active SaaS accounts are likely to churn within the next 30 days?**

---

## 3. Target Users

| User | Main Needs |
|---|---|
| Executive / SaaS Leadership | Revenue, ARR, account growth, churn pressure |
| Customer Success | High-priority accounts, churn probability, intervention signals |
| Product Team | Adoption, engagement, seat utilization, usage decline |
| Revenue Operations | Plan mix, billing frequency, discounts, revenue concentration |
| Data / Analytics Team | Data quality, churn labels, KPI consistency |
| Data Science Team | Model performance, threshold behavior, feature importance |

---

## 4. Upstream Synthetic Dataset

The raw dataset is generated in a separate public repository:

### [SaaS Product Analytics & Churn Synthetic Dataset](https://github.com/nqtrungg/saas-product-analytics-churn-synthetic-dataset)

The upstream repository acts as the **dataset-engineering layer** of the overall project.

It uses a **distribution-informed hybrid synthetic strategy**:

- Public SaaS datasets are used to calibrate aggregate distributions and realistic business patterns.
- New fictional FlowDesk accounts, users, subscription episodes, invoices, payment attempts, product events, support tickets, and churn events are generated from scratch.
- Hidden simulation states used internally for generation are not exposed as downstream ML features.

This separation creates a clean project boundary:

```text
saas-product-analytics-churn-synthetic-dataset
                │
                │  validated Parquet tables
                ▼
saas-product-analytics-churn
                │
                ├── SQL / DuckDB
                ├── Feature Engineering
                ├── Machine Learning
                ├── SHAP
                └── Power BI
```

---

## 5. Dataset Domains

The project uses nine related SaaS datasets.

| Table | Grain | Business Purpose |
|---|---|---|
| `accounts` | 1 row per account | Account profile, industry, region, acquisition |
| `users` | 1 row per user | User activation, role, account membership |
| `plans` | 1 row per plan version | Pricing, seats, feature configuration |
| `subscriptions` | 1 row per subscription episode | Trial, paid lifecycle, plan changes, cancellation |
| `churn_events` | 1 row per churn event | Effective churn timing and reason |
| `invoices` | 1 row per invoice | Billing activity and invoice outcomes |
| `payment_attempts` | 1 row per payment attempt | Payment success, failure, retry, recovery |
| `product_events` | 1 row per product event | Engagement, sessions, feature usage |
| `support_tickets` | 1 row per support ticket | Support demand, escalation, satisfaction |

### Simplified relational structure

```text
accounts
  ├── users
  ├── subscriptions ── plans
  │      ├── invoices ── payment_attempts
  │      └── churn_events
  ├── product_events ── users
  └── support_tickets
```

---

## 6. Tools Used

| Tool / Technology | Purpose |
|---|---|
| Python | Pipeline orchestration, modeling, scoring, explainability |
| Pandas | Data manipulation and export |
| DuckDB | Analytical warehouse and SQL engine |
| SQL | Source views, warehouse logic, feature engineering, validation |
| Parquet | Efficient raw and processed storage |
| Scikit-learn | Preprocessing pipelines and metrics |
| XGBoost | Gradient boosting churn model |
| LightGBM | Gradient boosting churn model |
| SHAP | Model explainability |
| Joblib | Model artifact persistence |
| YAML | Central project configuration |
| Pytest | Automated validation |
| Power BI | Dashboard and business decision-support layer |
| DAX | KPI and scenario measures |

---

## 7. Repository Structure

```text
saas-product-analytics-churn/
│
├── config/
│   └── project.yaml
│
├── data/
│   ├── raw/
│   │   ├── accounts.parquet
│   │   ├── users.parquet
│   │   ├── plans.parquet
│   │   ├── subscriptions.parquet
│   │   ├── churn_events.parquet
│   │   ├── invoices.parquet
│   │   ├── payment_attempts.parquet
│   │   ├── product_events.parquet
│   │   └── support_tickets.parquet
│   │
│   ├── processed/
│   └── warehouse/
│       └── saas_analytics.duckdb
│
├── docs/
│   ├── README.md
│   ├── project_scope.md
│   ├── synthetic_dataset_overview.md
│   ├── data_architecture_pipeline.md
│   ├── data_dictionary.md
│   ├── feature_engineering_and_leakage.md
│   ├── modeling_methodology.md
│   ├── powerbi_dashboard_design.md
│   └── validation_limitations_reproducibility.md
│
├── models/
│   └── churn_model.joblib
│
├── notebooks/
│   ├── 01_end_to_end.ipynb
│   ├── 02_churn_label_feature_engineering.ipynb
│   └── 03_model_scoring_explainability.ipynb
│
├── powerbi/
│   ├── README.md
│   ├── exports/
│   │   ├── account_monthly_kpi.csv
│   │   ├── company_monthly_kpi.csv
│   │   ├── account_churn_risk.csv
│   │   ├── model_performance.csv
│   │   └── shap_importance.csv
│   │
│   └── theme/
│       └── saas_churn_powerbi_theme.json
│
├── reports/
│   ├── figures/
│   ├── metrics.json
│   ├── shap_importance.csv
│   └── test_predictions.csv
│
├── sql/
│   ├── 01_sources.sql
│   ├── 02_warehouse.sql
│   ├── 03_feature_mart.sql
│   ├── 04_quality_checks.sql
│   ├── churn_labels/
│   │   ├── build_churn_labels.sql
│   │   └── validate_churn_label_pipeline.sql
│   └── feature_engineering/
│       ├── build_feature_pipeline.sql
│       └── validate_feature_pipeline.sql
│
├── src/
│   ├── build_warehouse.py
│   ├── train.py
│   ├── explain.py
│   ├── predict.py
│   ├── build_bi_marts.py
│   └── run_pipeline.py
│
├── tests/
├── Makefile
├── requirements.txt
└── README.md
```

---

## 8. Technical Architecture

```text
Synthetic Dataset Repository
          │
          ▼
9 Raw Parquet Tables
          │
          ▼
sql/01_sources.sql
          │
          ▼
DuckDB Source Views
          │
          ▼
sql/02_warehouse.sql
          │
          ▼
Dimensional / Analytical Warehouse
          │
          ▼
Point-in-Time Account Snapshots
          │
     ┌────┴────┐
     ▼         ▼
  30D Usage   90D Billing / Support
     └────┬────┘
          ▼
30-Day Forward Churn Label
          │
          ▼
mart.ml_churn_features
          │
          ▼
Temporal Split
          │
   ┌──────┴──────┐
   ▼             ▼
XGBoost       LightGBM
   └──────┬──────┘
          ▼
Validation Model Selection
          │
          ▼
Validation Threshold Selection
          │
          ▼
Future Test Holdout
          │
     ┌────┴────┐
     ▼         ▼
   SHAP      Scoring
     └────┬────┘
          ▼
Power BI Consumption Marts
          │
          ▼
5-Page Dashboard
```

---

## 9. Data Warehouse & Analytical Layer

The project uses DuckDB as a lightweight analytical warehouse.

### SQL layers

#### `sql/01_sources.sql`

Creates queryable views over the nine raw Parquet sources.

#### `sql/02_warehouse.sql`

Builds reusable analytical entities and business facts.

#### `sql/03_feature_mart.sql`

Builds:

```text
mart.ml_churn_features
```

with grain:

```text
account_id × snapshot_date
```

#### `sql/04_quality_checks.sql`

Validates data quality before modeling.

### Dedicated churn-label and feature SQL

The project also includes:

```text
sql/churn_labels/
├── build_churn_labels.sql
└── validate_churn_label_pipeline.sql
```

and:

```text
sql/feature_engineering/
├── build_feature_pipeline.sql
└── validate_feature_pipeline.sql
```

These scripts make the target and feature-generation logic explicit and version controlled.

---

## 10. Churn Target Definition

The project predicts churn over a **30-day forward horizon**.

For a month-end snapshot `t`:

```text
churn_30d = 1
```

when:

```text
t < churn_effective_at <= t + 30 days
```

Otherwise:

```text
churn_30d = 0
```

This creates a realistic forward-looking prediction task.

### Observation windows

| Feature Group | Lookback Window |
|---|---:|
| Product engagement | 30 days |
| Billing behavior | 90 days |
| Support behavior | 90 days |
| Account / subscription state | As of snapshot |

---

## 11. Point-in-Time Feature Engineering

All ML features must be observable at or before the snapshot date.

```text
Historical observations                Prediction horizon
<------------------------------|---------------------------->
                               t                         t + 30d
                            snapshot                    churn label
```

### Account features

- Region
- Industry
- Company size
- Acquisition channel
- Account tenure

### Subscription / revenue features

- Current plan
- Billing frequency
- Licensed seats
- Discount
- Net MRR
- Auto-renew flag

### Product / adoption features

- Active users
- Activated users
- Seat utilization
- Event count 30D
- Active users 30D
- Sessions 30D
- Feature groups 30D
- Qualifying events 30D
- Days since last product event

### Billing features

- Invoices 90D
- Billed amount 90D
- Bad invoices 90D
- Failed payments 90D

### Support features

- Tickets 90D
- Escalations 90D
- Average CSAT 90D
- Average resolution hours 90D

---

## 12. Leakage Controls

Leakage prevention is one of the core methodological requirements of the project.

The pipeline prevents:

- Product events after the snapshot entering the feature row
- Future billing outcomes entering historical billing features
- Future support outcomes entering historical support features
- Future churn information entering model features
- Hidden synthetic churn-propensity variables entering downstream data
- Validation/test information entering preprocessing fit
- Test performance influencing model selection
- Test performance influencing threshold selection

### Preprocessing leakage control

The preprocessing pipeline is fitted only on training data.

### Model-selection leakage control

Model selection is based on validation performance.

### Threshold leakage control

Classification threshold is optimized on validation and frozen before final test evaluation.

---

## 13. Temporal Train / Validation / Test Strategy

The model uses a chronological split instead of a random row split.

```text
Past                                         Future
|----------------|----------------|----------------|
     Train           Validation          Test
```

Configured split:

| Dataset | Period |
|---|---|
| Train | Before 2025-04-01 |
| Validation | 2025-04-01 to 2025-06-30 |
| Test | 2025-07-01 onward |

This better simulates the real-world task of training on historical customer behavior and predicting future churn.

---

## 14. Preprocessing Pipeline

### Numeric features

- Median imputation
- Standardization

### Categorical features

- Most-frequent imputation
- One-hot encoding
- Unknown-category handling

The fitted preprocessing object is stored with the final model artifact so the same transformations can be reused during scoring.

---

## 15. Churn Models

The project compares two gradient boosting models:

### XGBoost

Used as a strong tabular ML benchmark.

### LightGBM

Used as a high-performance challenger with efficient tree boosting.

### Class imbalance

Churn is a low-frequency positive class.

The project uses model-level class weighting instead of random oversampling of time-dependent snapshots.

---

## 16. Model Selection Strategy

### Primary metric

The champion model is selected using:

```text
Validation Average Precision
```

Average Precision is emphasized because churn is an imbalanced classification problem.

### Decision threshold

Model ranking and binary classification are treated separately.

The probability threshold is selected on validation data by maximizing:

```text
F1 Score
```

The threshold is then frozen before final test evaluation.

---

## 17. Model Results

### Validation and test comparison

| Model | Split | ROC AUC | Average Precision | Precision | Recall | F1 | Threshold |
|---|---|---:|---:|---:|---:|---:|---:|
| XGBoost | Validation | 0.813 | 0.410 | 0.889 | 0.364 | 0.516 | 0.765 |
| XGBoost | Test | 0.754 | 0.391 | 0.833 | 0.288 | 0.429 | 0.765 |
| **LightGBM** | **Validation** | **0.818** | **0.472** | **0.864** | **0.432** | **0.576** | **0.605** |
| **LightGBM** | **Test** | **0.758** | **0.373** | **0.818** | **0.346** | **0.486** | **0.605** |

### Champion model

```text
LightGBM
```

LightGBM is selected because it achieves the strongest validation Average Precision.

### Interpretation

The selected operating point is relatively conservative:

- Precision is high
- Recall is lower
- False positives are limited
- Some churners remain undetected

This behavior can be appropriate when Customer Success capacity is limited, but a real production system should optimize the operating threshold using intervention cost and business value.

---

## 18. Explainability with SHAP

The project uses **Tree SHAP** to understand global model behavior.

Generated outputs:

```text
reports/shap_importance.csv
reports/figures/shap_summary.png
```

### Important global drivers

Current exported SHAP results highlight features such as:

- Product event count 30D
- Account tenure
- Days since last event
- Tickets 90D
- Net MRR
- Qualifying events 30D
- Average CSAT 90D
- Sessions 30D
- Seat utilization
- Resolution time

### Interpretation rule

SHAP answers:

> Which features contributed to the model's prediction behavior?

It does **not** prove:

> Which variables causally cause churn?

The current Power BI layer intentionally uses **global SHAP only**.

Local account-level SHAP explanations are not shown unless a dedicated local-SHAP export is created.

---

## 19. Account Scoring

The final model artifact stores:

- Fitted preprocessing pipeline
- Champion LightGBM model
- Input feature list
- Classification threshold
- Target name
- Model metadata

Account scoring produces:

```text
churn_probability
predicted_churn
```

The Power BI scoring mart additionally contains:

```text
risk_band
prediction_outcome
```

### Risk bands

| Risk Band | Churn Probability |
|---|---:|
| Low | < 25% |
| Medium | 25% to < 50% |
| High | 50% to < 75% |
| Critical | ≥ 75% |

---

## 20. Revenue-Weighted Risk

A probability by itself does not measure business exposure.

The project therefore calculates:

```text
Expected MRR at Risk
=
Net MRR × Churn Probability
```

This combines:

- Customer value
- Predicted churn probability

and gives Customer Success a more useful prioritization metric.

Example:

```text
Account A
MRR = $5,000
Churn Probability = 10%

Expected MRR at Risk = $500
```

An account with a lower risk probability but much higher MRR can deserve more attention than a small account with a very high churn probability.

---

## 21. Power BI Consumption Layer

Power BI is intentionally treated as a **consumption and decision-support layer**, not the place where the core ML pipeline is recreated.

Generated BI marts:

```text
powerbi/exports/
├── account_monthly_kpi.csv
├── company_monthly_kpi.csv
├── account_churn_risk.csv
├── model_performance.csv
└── shap_importance.csv
```

### `account_monthly_kpi`

Grain:

```text
account × month
```

Used for:

- Segment filtering
- Product adoption
- Billing health
- Support friction
- Plan performance
- Revenue analytics

### `company_monthly_kpi`

Grain:

```text
portfolio × month
```

Used for:

- Executive trend KPIs
- Portfolio-level validation

### `account_churn_risk`

Grain:

```text
scored account × snapshot
```

Used for:

- Churn probability
- Risk bands
- Revenue exposure
- Retention prioritization

### `model_performance`

Used for:

- ROC-AUC
- Average Precision
- Precision
- Recall
- F1
- Confusion matrix

### `shap_importance`

Used for:

- Global SHAP feature importance

---

## 22. Power BI Data Model

Recommended core model:

```text
Dim_Date
   │
   └── 1:* → Fact_AccountMonthly

Fact_CompanyMonthly

Fact_ChurnRisk

Fact_ModelPerformance

Fact_SHAP
```

`Fact_ModelPerformance` and `Fact_SHAP` are intentionally disconnected analytical tables.

The churn-risk table can remain snapshot-oriented for the predictive dashboard pages.

---

## 23. Core KPI Definitions

| KPI | Definition |
|---|---|
| Total MRR | Sum of current recurring revenue |
| Run Rate ARR | Total MRR × 12 |
| Active Accounts | Distinct active accounts |
| Forward Churn Rate | Churning accounts / active accounts |
| Avg MRR / Account | MRR / active accounts |
| Avg Seat Utilization | Average active seat usage |
| Auto Renew Rate | Accounts with auto-renew enabled / accounts |
| Product Events 30D | Recent product-event count |
| Sessions 30D | Recent sessions |
| Failed Payments 90D | Failed collection attempts |
| Avg CSAT | Average recent support satisfaction |
| Scored Accounts | Distinct scored accounts |
| Avg Churn Probability | Average model probability |
| Expected MRR at Risk | MRR × churn probability |
| Estimated MRR Saved | Expected MRR at Risk × assumed retention success |

---

## 24. Main DAX Measures

### Total MRR

```DAX
Total MRR =
SUM(Fact_AccountMonthly[net_mrr])
```

### Run Rate ARR

```DAX
Run Rate ARR =
[Total MRR] * 12
```

### Active Accounts

```DAX
Active Accounts =
DISTINCTCOUNT(
    Fact_AccountMonthly[account_id]
)
```

### Forward Churn Rate

```DAX
Forward Churn Rate =
DIVIDE(
    SUM(Fact_AccountMonthly[churn_target]),
    COUNTROWS(Fact_AccountMonthly),
    0
)
```

### Average MRR per Account

```DAX
Avg MRR per Account =
DIVIDE(
    [Total MRR],
    [Active Accounts],
    0
)
```

### Average Seat Utilization

```DAX
Avg Seat Utilization =
AVERAGE(
    Fact_AccountMonthly[seat_utilization]
)
```

### Average Churn Probability

```DAX
Avg Churn Probability =
AVERAGE(
    Fact_ChurnRisk[churn_probability]
)
```

### Expected MRR at Risk

```DAX
Expected MRR at Risk =
SUMX(
    Fact_ChurnRisk,
    Fact_ChurnRisk[net_mrr] *
    Fact_ChurnRisk[churn_probability]
)
```

### High + Critical Accounts

```DAX
High Critical Accounts =
CALCULATE(
    DISTINCTCOUNT(Fact_ChurnRisk[account_id]),
    Fact_ChurnRisk[risk_band] IN {
        "High",
        "Critical"
    }
)
```

### Estimated MRR Saved

```DAX
Estimated MRR Saved =
[Expected MRR at Risk] *
[Retention Success Rate Value]
```

### Estimated ARR Saved

```DAX
Estimated ARR Saved =
[Estimated MRR Saved] * 12
```

---

## 25. Power BI Dashboard

The completed dashboard contains five pages.

---

### Page 1 — Executive Overview

![Executive Overview](images/01_executive_overview.png)

Purpose:

> Give leadership a high-level view of recurring revenue, customer scale, churn pressure, and portfolio health.

### Key KPIs

- Total MRR
- Run Rate ARR
- Active Accounts
- Forward Churn Rate
- Average MRR per Account
- Expected MRR at Risk

### Main visuals

- Monthly MRR Trend
- Active Accounts vs Churn
- MRR by Plan
- Customer Health Snapshot
- Revenue by Customer Segment

### Business takeaway

The page connects business growth with churn pressure so leadership can determine whether customer growth and recurring revenue are improving without hiding retention deterioration.

---

### Page 2 — Customer & Product Health

![Customer & Product Health](images/02_customer_product_health.png)

Purpose:

> Understand whether product adoption, engagement, billing health, and support signals are deteriorating.

### Key KPIs

- Average Seat Utilization
- Active Users
- Product Events 30D
- Sessions 30D
- Average Days Since Activity
- Average CSAT

### Main visuals

- Adoption Band vs Forward Churn
- Product Engagement Quality
- Billing Health
- Support Friction
- Support Operations

### Business takeaway

Low product adoption and poor engagement can be evaluated together with billing and support signals to identify customer-health deterioration before churn occurs.

---

### Page 3 — Subscription & Revenue

![Subscription & Revenue](images/03_subscription_revenue.png)

Purpose:

> Analyze recurring revenue quality across subscription plans and commercial characteristics.

### Key KPIs

- Total MRR
- Run Rate ARR
- Auto Renew Rate
- Annual Billing Share
- Billed Amount 90D
- Average Discount

### Main visuals

- Plan Mix & Churn Pressure
- Billing Frequency vs Churn
- MRR by Plan
- Revenue Concentration by Industry
- Commercial Quality Signals

### Business takeaway

This page identifies where recurring revenue is concentrated and whether plan, billing cadence, discounts, or invoice quality are associated with different retention behavior.

> Expansion / contraction MRR waterfalls are intentionally not included because the current BI marts do not contain a true MRR movement table.

---

### Page 4 — Churn Prediction & Explainability

![Churn Prediction & Explainability](images/04_churn_prediction_explainability.png)

Purpose:

> Show who is predicted to churn, how much revenue is exposed, how well the model performs, and which features globally influence predictions.

### Key KPIs

- Scored Accounts
- High + Critical Accounts
- Average Churn Probability
- Expected MRR at Risk
- Average Precision
- Recall

### Main visuals

- Risk Band Portfolio
- Global SHAP Top Drivers
- Champion Model Performance
- Prediction Outcomes / Confusion Matrix
- Explainability Scope

### Business takeaway

The page translates technical ML results into business-readable risk information without overstating model certainty or explainability.

---

### Page 5 — Retention Center

![Retention Center](images/05_retention_center.png)

Purpose:

> Turn churn scores into an actionable Customer Success priority queue.

### Key KPIs

- Priority Accounts
- Expected MRR at Risk
- Retention Success Assumption
- Estimated MRR Saved
- Estimated ARR Saved

### Main visual

**Customer Success Priority Queue**

Recommended fields:

- Account Name
- Plan
- MRR
- Churn Probability
- Risk Band
- Main Signal
- Recommended Action
- Expected MRR at Risk
- Estimated MRR Saved

### Prioritization rule

The queue is primarily sorted using:

```text
Expected MRR at Risk
```

rather than risk band alone.

### Business takeaway

Customer Success can prioritize limited capacity toward accounts that combine meaningful churn probability with meaningful recurring revenue exposure.

---

## 26. Retention Scenario Analysis

The dashboard uses a Power BI What-if parameter:

```text
Retention Success Rate
```

Suggested range:

```text
0% to 50%
```

The scenario measure is:

```text
Estimated MRR Saved
=
Expected MRR at Risk
× Retention Success Rate
```

and:

```text
Estimated ARR Saved
=
Estimated MRR Saved × 12
```

> **Important:** Estimated revenue saved is a scenario calculation, not a causal uplift estimate.

The project does not contain randomized treatment/control intervention data.

---

## 27. Recommended Retention Actions

Rule-based intervention logic can translate observable warning signals into Customer Success actions.

| Main Signal | Suggested Action |
|---|---|
| Failed payments | Billing intervention |
| Long inactivity | Customer Success outreach |
| Support escalation | Service recovery |
| Low seat utilization | Adoption campaign |
| No dominant operational signal | Manual account review |

These recommendations are transparent business rules.

They are not presented as local SHAP explanations.

---

## 28. Validation Strategy

Validation is performed at multiple layers.

### Source / warehouse

- Required column checks
- Primary-key checks
- Foreign-key checks
- Temporal consistency
- Valid categorical values

### Feature mart

- Unique `(account_id, snapshot_date)` grain
- Valid observation windows
- Numeric range checks
- Future-data leakage checks

### Churn target

- Churn must occur after snapshot
- Churn must fall inside the 30-day horizon
- Label keys must remain unique

### Modeling

- Train-only preprocessing
- Chronological validation
- Frozen test holdout
- Metric range validation

### Power BI marts

- Duplicate key checks
- Probability range checks
- Model-metric range checks

---

## 29. Reproducibility

The project uses:

- Central YAML configuration
- Fixed random seed
- Version-controlled SQL
- Explicit snapshot windows
- Fixed temporal split dates
- Reusable fitted model artifact
- Scripted BI mart creation
- Dedicated validation SQL
- Automated tests

Core configuration:

```text
config/project.yaml
```

Typical project settings include:

```text
Random seed: 42
Prediction horizon: 30 days
Short observation window: 30 days
Long observation window: 90 days
Validation start: 2025-04-01
Test start: 2025-07-01
Primary metric: Average Precision
Threshold objective: F1
```

---

## 30. How to Reproduce This Project

### Step 1 — Clone repository

```bash
git clone https://github.com/nqtrungg/saas-product-analytics-churn.git
cd saas-product-analytics-churn
```

### Step 2 — Create virtual environment

Windows:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### Step 3 — Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4 — Add raw Parquet files

Place the nine upstream files under:

```text
data/raw/
```

Expected:

```text
accounts.parquet
users.parquet
plans.parquet
subscriptions.parquet
churn_events.parquet
invoices.parquet
payment_attempts.parquet
product_events.parquet
support_tickets.parquet
```

### Step 5 — Build warehouse

```bash
python src/build_warehouse.py
```

### Step 6 — Train models

```bash
python src/train.py
```

### Step 7 — Generate SHAP outputs

```bash
python src/explain.py
```

### Step 8 — Build Power BI marts

```bash
python src/build_bi_marts.py
```

### Step 9 — Run complete pipeline

Alternatively:

```bash
python src/run_pipeline.py
```

### Step 10 — Run tests

```bash
pytest -q
```

### Step 11 — Open Power BI

Connect the dashboard to:

```text
powerbi/exports/
```

and apply:

```text
powerbi/theme/saas_churn_powerbi_theme.json
```

---

## 31. Main Project Outputs

```text
data/warehouse/saas_analytics.duckdb

models/churn_model.joblib

reports/metrics.json
reports/test_predictions.csv
reports/shap_importance.csv
reports/figures/shap_summary.png

powerbi/exports/account_monthly_kpi.csv
powerbi/exports/company_monthly_kpi.csv
powerbi/exports/account_churn_risk.csv
powerbi/exports/model_performance.csv
powerbi/exports/shap_importance.csv
```

---

## 32. Key Analytical Insights

The final project supports several important business conclusions.

### 1. Churn risk should not be evaluated using probability alone

A high churn probability on a very small account may represent less revenue exposure than a moderate probability on a high-MRR account.

This is why the dashboard prioritizes:

```text
MRR × Churn Probability
```

### 2. Product engagement is a major predictive signal

Global SHAP results show strong model reliance on recent product-event activity, feature usage, engagement recency, and account tenure.

### 3. Customer health is multi-dimensional

Potential churn signals can appear across:

- Product usage
- Seat adoption
- Billing
- Support
- Contract characteristics

A useful retention workflow should combine those views instead of relying on one isolated metric.

### 4. The model threshold reflects an operational trade-off

The champion model has relatively high precision but lower recall at the selected validation-F1 threshold.

This means:

- fewer false alarms;
- but more missed churners.

The best threshold in a real company should depend on Customer Success capacity and intervention economics.

### 5. Explainability must be interpreted carefully

Global SHAP helps explain model behavior.

It does not establish causal churn drivers.

### 6. Retention value should be presented as scenario analysis

Without intervention/control outcomes, the project does not claim a causal estimate of revenue saved.

---

## 33. Project Skills Demonstrated

This project demonstrates:

- Business problem framing
- Synthetic dataset strategy
- Relational data understanding
- SQL transformation
- DuckDB analytics engineering
- Dimensional modeling
- Point-in-time feature engineering
- Churn-label design
- Temporal leakage prevention
- Data-quality validation
- Machine learning preprocessing
- Imbalanced classification
- XGBoost modeling
- LightGBM modeling
- Chronological validation
- Model selection
- Threshold optimization
- ROC-AUC interpretation
- Precision / Recall / F1 interpretation
- Average Precision
- Confusion matrix analysis
- SHAP explainability
- Model artifact persistence
- Account-level scoring
- Revenue-at-risk prioritization
- Power BI data modeling
- DAX
- Dashboard UI design
- Business storytelling
- Retention decision-support design
- Documentation and reproducibility

---

## 34. Resume Bullet

**SaaS Product Analytics & Churn Prediction**

Built an end-to-end B2B SaaS churn analytics and machine learning project using Python, SQL, DuckDB, XGBoost, LightGBM, SHAP, and Power BI. Engineered leakage-safe account-month features across product usage, subscription, billing, and support domains; implemented chronological validation and 30-day churn prediction; selected LightGBM using validation Average Precision; generated global SHAP explanations and account-level churn scores; and designed a five-page Power BI dashboard that converts model probability into revenue-weighted Customer Success prioritization.

---

## 35. Portfolio Interview Summary

A concise way to explain the project:

> I built an end-to-end B2B SaaS churn prediction project. The raw data comes from a separate synthetic-data engineering repository containing nine relational SaaS tables. I modeled the data in DuckDB, created monthly point-in-time account snapshots, engineered recent product, billing, support, and subscription features, and labeled whether an account churned within the next 30 days. I used chronological train, validation, and test periods to avoid temporal leakage, compared XGBoost and LightGBM, selected the champion using validation Average Precision, and froze the classification threshold before evaluating the future test period. I then used SHAP for global explainability and exported account risk scores into Power BI, where I built a five-page dashboard covering executive metrics, customer health, subscription analytics, model performance, and retention prioritization using Expected MRR at Risk.

---

## 36. Limitations

1. The dataset is synthetic.
2. Model performance should not be interpreted as real-world expected performance.
3. Multiple monthly observations from the same account are correlated.
4. Formal probability calibration is not implemented.
5. The current threshold is optimized using validation F1 rather than business cost.
6. Current Power BI explainability is global SHAP only.
7. Local SHAP is not currently exported.
8. Risk features reflect synthetic-generator assumptions.
9. Retention recommendations are rule based.
10. Estimated revenue saved is scenario-based rather than causal.
11. No randomized retention intervention data exists.
12. No real-time production inference pipeline is included.

---

## 37. Future Improvements

Potential extensions include:

- Account-level local SHAP export
- Probability calibration
- Top-K / capacity-aware model evaluation
- Economic threshold optimization
- Retention intervention history
- Treatment vs control experiments
- Uplift modeling
- Customer cohort backtesting
- Model drift monitoring
- Real SaaS data validation
- MRR movement mart for expansion / contraction analysis
- Churn-reason modeling

---

## 38. Documentation

Detailed project documentation is available under:

```text
docs/
```

including:

- Project scope
- Synthetic dataset overview
- Data architecture
- Data dictionary
- Feature engineering and leakage
- Modeling methodology
- Power BI dashboard design
- Validation, limitations, and reproducibility

The synthetic dataset engineering process is documented separately at:

### [saas-product-analytics-churn-synthetic-dataset](https://github.com/nqtrungg/saas-product-analytics-churn-synthetic-dataset)

---

## 39. Project Status

**Status: Completed**

Completed deliverables:

- Synthetic dataset handoff
- Raw relational Parquet dataset
- DuckDB analytical warehouse
- SQL warehouse scripts
- Churn label pipeline
- Point-in-time feature engineering
- Data-quality validation
- Temporal train / validation / test datasets
- XGBoost model
- LightGBM model
- Champion model selection
- Frozen threshold evaluation
- Model metrics export
- Test scoring output
- Global SHAP output
- Power BI BI marts
- Power BI theme
- Five-page Power BI dashboard
- Dashboard screenshots / PDF
- Detailed project documentation
- Project handbook PDF
- GitHub-ready README

---

## 40. Related Repository

### Synthetic Dataset Engineering

[https://github.com/nqtrungg/saas-product-analytics-churn-synthetic-dataset](https://github.com/nqtrungg/saas-product-analytics-churn-synthetic-dataset)

The synthetic repository owns the generation and validation of the upstream nine-table SaaS dataset.

This repository owns the downstream:

```text
SQL
→ DuckDB
→ Feature Engineering
→ Churn Modeling
→ SHAP
→ Scoring
→ Power BI
```

---

## 41. Author

**Trung Nguyen**  
Artificial Intelligence / Data Analytics

This project was developed as an end-to-end portfolio case study demonstrating Python, SQL, DuckDB, machine learning, churn analytics, SHAP explainability, Power BI, data storytelling, and business decision-support skills.
