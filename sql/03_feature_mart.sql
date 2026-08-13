CREATE SCHEMA IF NOT EXISTS mart;
CREATE OR REPLACE TABLE mart.ml_churn_features AS
WITH snapshots AS (
    SELECT (date_trunc('month', d) + INTERVAL '1 month' - INTERVAL '1 day')::DATE snapshot_date
    FROM generate_series(DATE '{first_snapshot}', DATE '{last_snapshot}', INTERVAL '1 month') t(d)
),
eligible AS (
    SELECT s.snapshot_date, a.*,
           sub.subscription_id, sub.plan_id, sub.billing_frequency,
           sub.licensed_seats, sub.discount_pct, sub.net_mrr, sub.auto_renew_flag
    FROM snapshots s
    JOIN dw.dim_account a ON a.signup_at::DATE <= s.snapshot_date
    JOIN LATERAL (
        SELECT * FROM dw.fact_subscription_episode x
        WHERE x.account_id=a.account_id AND x.episode_start_at::DATE <= s.snapshot_date
          AND (x.episode_end_at IS NULL OR x.episode_end_at::DATE > s.snapshot_date)
        ORDER BY x.episode_start_at DESC LIMIT 1
    ) sub ON TRUE
),
events AS (
    SELECT e.account_id, s.snapshot_date,
      count(*) FILTER (WHERE p.event_timestamp > s.snapshot_date - INTERVAL '{observation_days} days') event_count_30d,
      count(DISTINCT p.user_id) FILTER (WHERE p.event_timestamp > s.snapshot_date - INTERVAL '{observation_days} days') active_users_30d,
      count(DISTINCT p.session_id) FILTER (WHERE p.event_timestamp > s.snapshot_date - INTERVAL '{observation_days} days') sessions_30d,
      count(DISTINCT p.feature_group) FILTER (WHERE p.event_timestamp > s.snapshot_date - INTERVAL '{observation_days} days') feature_groups_30d,
      count(*) FILTER (WHERE p.is_qualifying_activity AND p.event_timestamp > s.snapshot_date - INTERVAL '{observation_days} days') qualifying_events_30d,
      date_diff('day', max(p.event_timestamp)::DATE, s.snapshot_date) days_since_last_event
    FROM eligible e JOIN snapshots s ON s.snapshot_date=e.snapshot_date
    LEFT JOIN dw.fact_product_event p ON p.account_id=e.account_id AND p.event_timestamp::DATE <= s.snapshot_date
      AND p.event_timestamp::DATE > s.snapshot_date - INTERVAL '{long_observation_days} days'
    GROUP BY 1,2
),
users AS (
 SELECT e.account_id,e.snapshot_date,
   count(*) FILTER (WHERE u.created_at::DATE<=e.snapshot_date AND (u.deactivated_at IS NULL OR u.deactivated_at::DATE>e.snapshot_date)) active_user_count,
   count(*) FILTER (WHERE u.activated_at::DATE<=e.snapshot_date) activated_user_count
 FROM eligible e LEFT JOIN dw.dim_user u ON u.account_id=e.account_id GROUP BY 1,2
),
billing_inv AS (
 SELECT e.account_id,e.snapshot_date,
   count(DISTINCT i.invoice_id) FILTER (WHERE i.invoice_date > e.snapshot_date-INTERVAL '{long_observation_days} days') invoices_90d,
   coalesce(sum(i.total_amount) FILTER (WHERE i.invoice_date > e.snapshot_date-INTERVAL '{long_observation_days} days'),0) billed_amount_90d,
   count(DISTINCT i.invoice_id) FILTER (WHERE i.invoice_status IN ('failed','past_due','uncollectible') AND i.invoice_date > e.snapshot_date-INTERVAL '{long_observation_days} days') bad_invoices_90d
 FROM eligible e LEFT JOIN dw.fact_invoice i ON i.account_id=e.account_id AND i.invoice_date<=e.snapshot_date
 GROUP BY 1,2
),
billing_pay AS (
 SELECT e.account_id,e.snapshot_date,
   count(*) FILTER (WHERE p.payment_status='failed' AND p.attempted_at::DATE > e.snapshot_date-INTERVAL '{long_observation_days} days') failed_payments_90d
 FROM eligible e LEFT JOIN dw.fact_invoice i ON i.account_id=e.account_id
 LEFT JOIN dw.fact_payment_attempt p ON p.invoice_id=i.invoice_id AND p.attempted_at::DATE<=e.snapshot_date
 GROUP BY 1,2
),
support AS (
 SELECT e.account_id,e.snapshot_date,
   count(t.ticket_id) FILTER (WHERE t.submitted_at::DATE > e.snapshot_date-INTERVAL '{long_observation_days} days') tickets_90d,
   count(t.ticket_id) FILTER (WHERE t.escalation_flag AND t.submitted_at::DATE > e.snapshot_date-INTERVAL '{long_observation_days} days') escalations_90d,
   avg(t.satisfaction_score) FILTER (WHERE t.submitted_at::DATE > e.snapshot_date-INTERVAL '{long_observation_days} days') avg_csat_90d,
   avg(date_diff('hour',t.submitted_at,t.resolved_at)) FILTER (WHERE t.submitted_at::DATE > e.snapshot_date-INTERVAL '{long_observation_days} days') avg_resolution_hours_90d
 FROM eligible e LEFT JOIN dw.fact_support_ticket t ON t.account_id=e.account_id AND t.submitted_at::DATE<=e.snapshot_date GROUP BY 1,2
)
SELECT e.account_id,e.snapshot_date,e.region,e.industry,e.company_size_band,e.acquisition_channel,
 e.plan_id,e.billing_frequency,e.licensed_seats,e.discount_pct,e.net_mrr,e.auto_renew_flag,
 date_diff('day',e.signup_at::DATE,e.snapshot_date) tenure_days,
 u.active_user_count,u.activated_user_count,
 round(u.active_user_count/nullif(e.licensed_seats,0),4) seat_utilization,
 ev.event_count_30d,ev.active_users_30d,ev.sessions_30d,ev.feature_groups_30d,ev.qualifying_events_30d,ev.days_since_last_event,
 bi.invoices_90d,bi.billed_amount_90d,bi.bad_invoices_90d,bp.failed_payments_90d,
 sp.tickets_90d,sp.escalations_90d,sp.avg_csat_90d,sp.avg_resolution_hours_90d,
 CASE WHEN EXISTS (SELECT 1 FROM dw.fact_churn_event c WHERE c.account_id=e.account_id
   AND c.churn_effective_at::DATE>e.snapshot_date
   AND c.churn_effective_at::DATE<=e.snapshot_date+INTERVAL '{label_horizon_days} days') THEN 1 ELSE 0 END AS {target_column}
FROM eligible e
LEFT JOIN events ev USING(account_id,snapshot_date)
LEFT JOIN users u USING(account_id,snapshot_date)
LEFT JOIN billing_inv bi USING(account_id,snapshot_date)
LEFT JOIN billing_pay bp USING(account_id,snapshot_date)
LEFT JOIN support sp USING(account_id,snapshot_date);
