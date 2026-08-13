# Modeling Methodology

## Prediction task

Binary classification of `churn_30d`.

## Temporal split

Configured in `config/project.yaml`:

- Train: before `2025-04-01`
- Validation: `2025-04-01` through `2025-06-30`
- Test: `2025-07-01` onward

## Preprocessing

Numeric:
- median imputation;
- standardization.

Categorical:
- most-frequent imputation;
- one-hot encoding;
- unknown-category handling.

The preprocessing object is fitted on training data only.

## Candidate models

- XGBoost
- LightGBM

Class imbalance is handled by model-level class weighting.

## Model-selection metric

Primary metric:

**Average Precision**

The champion is selected from validation performance only.

## Threshold selection

The binary decision threshold is selected on validation by maximizing F1, then frozen before test evaluation.

## Current model results

| Model | Split | ROC-AUC | Average Precision | Precision | Recall | F1 | Threshold |
|---|---|---:|---:|---:|---:|---:|---:|
| XGBoost | Validation | 0.813 | 0.410 | 0.889 | 0.364 | 0.516 | 0.765 |
| XGBoost | Test | 0.754 | 0.391 | 0.833 | 0.288 | 0.429 | 0.765 |
| **LightGBM** | **Validation** | **0.818** | **0.472** | **0.864** | **0.432** | **0.576** | **0.605** |
| **LightGBM** | **Test** | **0.758** | **0.373** | **0.818** | **0.346** | **0.486** | **0.605** |

Champion: **LightGBM**

The selected operating point is conservative: precision is high relative to recall.

## SHAP

Tree SHAP is calculated on a reproducible holdout sample.

Current outputs:
- `reports/shap_importance.csv`
- `reports/figures/shap_summary.png`

Current Power BI explainability is global only.

## Scoring artifact

`models/churn_model.joblib` stores:
- fitted preprocessor;
- champion estimator;
- feature list;
- threshold;
- model name;
- target;
- label horizon.

## Production considerations

Not implemented:
- calibration;
- cost-sensitive threshold optimization;
- intervention outcome tracking;
- uplift modeling;
- drift monitoring;
- automated retraining.
