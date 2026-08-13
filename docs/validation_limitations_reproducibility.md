# Validation, Limitations and Reproducibility

## Validation layers

The project validates:
- schema and required columns;
- primary-key uniqueness;
- relationship integrity;
- temporal ordering;
- feature-mart grain;
- churn-label logic;
- probability ranges;
- metric ranges;
- Power BI mart duplicate keys.

## Power BI mart checks

`src/build_bi_marts.py` explicitly checks:
- duplicate account-month keys;
- churn probabilities outside `[0,1]`;
- model metrics outside `[0,1]`.

The mart build fails when checks do not pass.

## Reproducibility

Core controls:
- `config/project.yaml`
- fixed random seed `42`
- fixed snapshot range
- fixed observation windows
- fixed validation/test dates
- version-controlled SQL
- reusable fitted artifact
- exported BI marts

Recommended Python: 3.11 or 3.12.

## Limitations

### Synthetic source data
Model performance is not expected production performance.

### Class imbalance
Churn is rare.

### Repeated accounts
Monthly rows from the same account are correlated.

### Calibration
Formal probability calibration is not implemented.

### Threshold
F1 is used as a reproducible heuristic; real deployment should optimize around capacity and economics.

### SHAP
SHAP explains model behavior, not causal effects.

### Retention impact
Power BI may compute:

`Expected MRR at Risk = MRR × churn probability`

and:

`Estimated MRR Saved = Expected MRR at Risk × assumed success rate`

The second quantity is scenario-based—not causal uplift.

## Appropriate claims

Appropriate:
- leakage-aware temporal churn pipeline;
- validated SQL feature mart;
- boosted-tree comparison;
- future holdout evaluation;
- global SHAP;
- revenue-aware retention prioritization.

Not appropriate:
- production-ready model;
- causal churn drivers;
- guaranteed revenue saved;
- real-company expected model performance.

## Future work

- local SHAP export;
- probability calibration;
- capacity-aware thresholding;
- retention intervention history;
- treatment/control data;
- uplift modeling;
- cohort backtesting;
- validation on real SaaS data.
