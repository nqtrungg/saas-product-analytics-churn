# Feature Engineering and Leakage Controls

## Snapshot grain

Each modeling row represents:

`account_id × snapshot_date`

## Target

At snapshot `t`:

`churn_30d = 1`

when:

`t < churn_effective_at <= t + 30 days`

## Observation windows

### 30D product behavior
- events
- active users
- sessions
- feature breadth
- qualifying activity
- recency

### 90D operational behavior
- invoices
- billed amount
- bad invoices
- failed payments
- tickets
- escalations
- CSAT
- resolution time

## Point-in-time discipline

```text
Historical observable data      Future label
<--------------------------|------------------->
                           t                t+30d
                       snapshot
```

Features can only use information available on or before `t`.

## Main leakage controls

- No future product events.
- No future billing/payment outcomes.
- No future support outcomes.
- Future churn event is label-only.
- Hidden synthetic simulation state is excluded.
- Preprocessing is fitted only on training rows.
- Test data does not choose the model.
- Test data does not choose the threshold.

## Temporal validation

```text
Train → Validation → Test
Past                    Future
```

This better represents future scoring than a random row split.

## Repeated-account limitation

An account can appear in multiple monthly snapshots. Temporal splitting reduces future leakage but does not make repeated account observations statistically independent.

## Explainability boundary

High SHAP importance means a feature influenced model predictions. It does not prove a causal churn mechanism.
