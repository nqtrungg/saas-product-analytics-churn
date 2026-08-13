-- Validation checks for mart.ml_churn_features.
CREATE OR REPLACE TEMP TABLE feature_validation AS
SELECT 'duplicate_grain' AS check_name,
       COUNT(*) - COUNT(DISTINCT (account_id, snapshot_date)) AS issue_count
FROM mart.ml_churn_features
UNION ALL
SELECT 'null_target', COUNT(*) FILTER (WHERE {target_column} IS NULL)
FROM mart.ml_churn_features
UNION ALL
SELECT 'future_snapshot', COUNT(*) FILTER (WHERE snapshot_date > DATE '{last_snapshot}')
FROM mart.ml_churn_features;
