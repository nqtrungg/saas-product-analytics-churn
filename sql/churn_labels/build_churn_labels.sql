-- Canonical churn labels for the final portfolio package.
-- Grain: account x monthly snapshot. Target: churn in the next {label_horizon_days} days.
CREATE SCHEMA IF NOT EXISTS mart;

CREATE OR REPLACE TABLE mart.churn_labels AS
WITH snapshots AS (
    SELECT (date_trunc('month', d) + INTERVAL '1 month' - INTERVAL '1 day')::DATE AS snapshot_date
    FROM generate_series(DATE '{first_snapshot}', DATE '{last_snapshot}', INTERVAL '1 month') t(d)
),
eligible AS (
    SELECT
        s.snapshot_date,
        a.account_id,
        sub.subscription_id,
        sub.plan_id,
        sub.billing_frequency,
        sub.licensed_seats,
        sub.net_mrr
    FROM snapshots s
    JOIN dw.dim_account a
      ON a.signup_at::DATE <= s.snapshot_date
    JOIN LATERAL (
        SELECT *
        FROM dw.fact_subscription_episode x
        WHERE x.account_id = a.account_id
          AND x.episode_start_at::DATE <= s.snapshot_date
          AND (x.episode_end_at IS NULL OR x.episode_end_at::DATE > s.snapshot_date)
        ORDER BY x.episode_start_at DESC
        LIMIT 1
    ) sub ON TRUE
)
SELECT
    e.account_id,
    e.snapshot_date,
    e.subscription_id,
    e.plan_id,
    e.billing_frequency,
    e.licensed_seats,
    e.net_mrr,
    CASE WHEN EXISTS (
        SELECT 1
        FROM dw.fact_churn_event c
        WHERE c.account_id = e.account_id
          AND c.churn_effective_at::DATE > e.snapshot_date
          AND c.churn_effective_at::DATE <= e.snapshot_date + INTERVAL '{label_horizon_days} days'
    ) THEN 1 ELSE 0 END::INTEGER AS {target_column}
FROM eligible e
ORDER BY e.snapshot_date, e.account_id;
