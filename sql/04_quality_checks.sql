SELECT 'duplicate_account_snapshot' AS check_name, count(*) AS issue_count
FROM (
    SELECT account_id, snapshot_date, count(*) AS n
    FROM mart.ml_churn_features
    GROUP BY 1,2
    HAVING count(*) > 1
)
UNION ALL
SELECT 'null_target', count(*)
FROM mart.ml_churn_features
WHERE {target_column} IS NULL
UNION ALL
SELECT 'invalid_target', count(*)
FROM mart.ml_churn_features
WHERE {target_column} NOT IN (0,1)
UNION ALL
SELECT 'negative_tenure', count(*)
FROM mart.ml_churn_features
WHERE tenure_days < 0
UNION ALL
SELECT 'negative_mrr', count(*)
FROM mart.ml_churn_features
WHERE net_mrr < 0
UNION ALL
SELECT 'negative_activity_counts', count(*)
FROM mart.ml_churn_features
WHERE coalesce(event_count_30d,0) < 0
   OR coalesce(active_users_30d,0) < 0
   OR coalesce(tickets_90d,0) < 0;
