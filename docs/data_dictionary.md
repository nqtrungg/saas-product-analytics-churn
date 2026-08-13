# Data Dictionary

## Raw source tables

| Table | Grain | Main role |
|---|---|---|
| `accounts` | account | customer profile and acquisition |
| `users` | user | activation, status and role |
| `plans` | plan version | price, seats and features |
| `subscriptions` | subscription episode | contract lifecycle and MRR |
| `churn_events` | churn event | effective churn date |
| `invoices` | invoice | billing outcomes |
| `payment_attempts` | payment attempt | collection behavior |
| `product_events` | event | engagement and adoption |
| `support_tickets` | ticket | support friction |

## ML feature mart

**Grain:** `(account_id, snapshot_date)`

### Account profile
- `region`
- `industry`
- `company_size_band`
- `acquisition_channel`
- `tenure_days`

### Contract / revenue
- `plan_id`
- `billing_frequency`
- `licensed_seats`
- `discount_pct`
- `net_mrr`
- `auto_renew_flag`

### User and seat adoption
- `active_user_count`
- `activated_user_count`
- `seat_utilization`

### Product engagement — 30 days
- `event_count_30d`
- `active_users_30d`
- `sessions_30d`
- `feature_groups_30d`
- `qualifying_events_30d`
- `days_since_last_event`

### Billing — 90 days
- `invoices_90d`
- `billed_amount_90d`
- `bad_invoices_90d`
- `failed_payments_90d`

### Support — 90 days
- `tickets_90d`
- `escalations_90d`
- `avg_csat_90d`
- `avg_resolution_hours_90d`

### Target
- `churn_30d`: future effective churn within 30 days after snapshot.

## Power BI marts

### `account_monthly_kpi.csv`
Account × month. Includes dimensions, revenue, usage, billing, support, target, and descriptive health bands.

### `company_monthly_kpi.csv`
Portfolio × month. Includes MRR, ARR, active accounts, usage, churn rate, and warning-signal counts.

### `account_churn_risk.csv`
Scored account × snapshot. Includes:
- account metadata;
- selected business features;
- `churn_probability`;
- `predicted_churn`;
- `actual_churn`;
- `risk_band`;
- `prediction_outcome`.

Risk bands:
- Low: `< 0.25`
- Medium: `0.25–<0.50`
- High: `0.50–<0.75`
- Critical: `>=0.75`

### `model_performance.csv`
Validation/test metrics and confusion-matrix counts.

### `shap_importance.csv`
Global model explainability:
- `feature`
- `mean_abs_shap`
