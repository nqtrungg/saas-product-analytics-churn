# Data Architecture and Pipeline

## End-to-end flow

```text
Upstream Synthetic Dataset
        ↓
9 Raw Parquet Tables
        ↓
sql/01_sources.sql
        ↓
sql/02_warehouse.sql
        ↓
DuckDB Dimensional Warehouse
        ↓
Point-in-Time Account Snapshots
        ↓
30D / 90D Historical Features
        ↓
30-Day Forward Churn Label
        ↓
mart.ml_churn_features
        ↓
Chronological Split
        ↓
XGBoost + LightGBM
        ↓
Validation Model Selection
        ↓
Validation Threshold Selection
        ↓
Future Test Holdout
        ↓
Global SHAP + Account Scoring
        ↓
Power BI Marts
```

## Source layer

`data/raw/`:

- `accounts.parquet`
- `users.parquet`
- `plans.parquet`
- `subscriptions.parquet`
- `churn_events.parquet`
- `invoices.parquet`
- `payment_attempts.parquet`
- `product_events.parquet`
- `support_tickets.parquet`

## SQL layer

- `sql/01_sources.sql` — source views.
- `sql/02_warehouse.sql` — dimensions and business facts.
- `sql/03_feature_mart.sql` — `mart.ml_churn_features`.
- `sql/04_quality_checks.sql` — validation.
- `sql/churn_labels/*` — explicit label build/validation used by Notebook 02.
- `sql/feature_engineering/*` — feature pipeline build/validation.

## Python layer

### `src/build_warehouse.py`
Builds DuckDB and analytical marts.

### `src/train.py`
- chronological split;
- train-only preprocessing;
- XGBoost/LightGBM fitting;
- validation model selection;
- validation F1 threshold selection;
- future holdout evaluation;
- model and metrics output.

### `src/explain.py`
Generates global SHAP outputs.

### `src/predict.py`
Scores compatible feature CSVs.

### `src/build_bi_marts.py`
Builds:
- `bi.account_monthly_kpi`
- `bi.company_monthly_kpi`
- `bi.account_churn_risk`
- `bi.model_performance`

and exports them to `powerbi/exports`.

### `src/run_pipeline.py`
Supported end-to-end entry point.

## Configuration

`config/project.yaml` controls:

- database path;
- snapshot range;
- 30D and 90D windows;
- 30-day label horizon;
- validation start;
- test start;
- primary metric;
- threshold objective;
- SHAP sample size;
- random seed.

## Design principle

Power BI is a consumption layer. Churn target, features, preprocessing, model logic, and scores stay in SQL/Python so the analysis remains reproducible outside the BI report.
