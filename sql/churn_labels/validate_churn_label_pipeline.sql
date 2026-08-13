-- Validation checks for mart.churn_labels.
CREATE OR REPLACE TEMP TABLE churn_label_validation AS
SELECT 'duplicate_grain' AS check_name,
       COUNT(*) - COUNT(DISTINCT (account_id, snapshot_date)) AS issue_count
FROM mart.churn_labels
UNION ALL
SELECT 'null_target', COUNT(*) FILTER (WHERE {target_column} IS NULL)
FROM mart.churn_labels
UNION ALL
SELECT 'invalid_target', COUNT(*) FILTER (WHERE {target_column} NOT IN (0,1))
FROM mart.churn_labels
UNION ALL
SELECT 'snapshot_out_of_range', COUNT(*) FILTER (
    WHERE snapshot_date < DATE '{first_snapshot}' OR snapshot_date > DATE '{last_snapshot}'
)
FROM mart.churn_labels;
