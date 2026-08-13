# Project Scope and Business Problem

## Business context

FlowDesk is a fictional B2B SaaS environment used to demonstrate a realistic account-level churn analytics workflow.

Customer Success teams have limited capacity. The project therefore asks:

> **At each month-end snapshot, which currently active customer accounts are most likely to churn within the next 30 days, why is the model assigning that risk, and which accounts represent the greatest revenue exposure?**

## Analytical unit

- Entity: B2B SaaS customer account
- Grain: `account_id × snapshot_date`
- Target: `churn_30d`
- Prediction horizon: 30 days
- Product observation window: 30 days
- Billing/support observation window: 90 days

## Objectives

1. Ingest nine related SaaS operational tables.
2. Model them in DuckDB.
3. Build a compact dimensional warehouse.
4. Create leakage-safe point-in-time account snapshots.
5. Construct a 30-day forward churn target.
6. Validate schema, grain, time logic, and business rules.
7. Train XGBoost and LightGBM.
8. Select the champion using chronological validation.
9. Freeze the classification threshold before test evaluation.
10. Explain global model behavior with SHAP.
11. Score accounts and expose revenue-weighted risk.
12. Export Power BI-ready marts.
13. Translate predictions into retention prioritization.

## In scope

- Multi-domain synthetic SaaS inputs
- DuckDB / SQL warehouse
- Data quality checks
- Point-in-time feature engineering
- Temporal train/validation/test
- XGBoost and LightGBM
- Imbalanced classification metrics
- Global SHAP
- Account churn scores
- Risk-band reporting
- Expected MRR at Risk
- Power BI consumption layer
- Scenario-based retention impact

## Explicitly excluded

- Cloud deployment
- Real-time inference API
- Docker/Kubernetes
- MLflow/model registry
- Automated retraining
- Production drift alerts
- CRM write-back
- Automated outreach
- Causal uplift modeling
- Production SLA/on-call infrastructure

These exclusions are deliberate. The repository is a focused Data Science portfolio project rather than a full MLOps platform.

## Main deliverables

| Layer | Deliverable |
|---|---|
| Raw inputs | Nine Parquet tables |
| Warehouse | `data/warehouse/saas_analytics.duckdb` |
| Feature layer | `mart.ml_churn_features` |
| Model | `models/churn_model.joblib` |
| Metrics | `reports/metrics.json` |
| Predictions | `reports/test_predictions.csv` |
| Explainability | `reports/shap_importance.csv` and SHAP figure |
| BI | `powerbi/exports/*.csv` |
| Dashboard | Five-page Power BI design |
