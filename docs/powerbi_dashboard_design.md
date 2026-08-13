# SaaS Product Analytics & Churn Prediction
## Updated Power BI Dashboard Design Specification

**Dashboard:** 5 main pages  
**Target canvas:** 1440 × 810 px  
**Latest account-month available:** September 2025  
**Latest scoring snapshot:** 2025-09-30  
**Data sources:** the five updated CSV exports supplied for Power BI.

---

# 1. Data Sources and Scope

## `Fact_AccountMonthly` — `account_monthly_kpi.csv`

**Grain:** account × month.

Key groups:

- Dimensions: `account_id`, `region`, `industry`, `company_size_band`, `acquisition_channel`, `plan_id`, `billing_frequency`
- Commercial: `licensed_seats`, `discount_pct`, `net_mrr`, `auto_renew_flag`, `tenure_days`
- Product: `active_user_count`, `activated_user_count`, `seat_utilization`, `event_count_30d`, `active_users_30d`, `sessions_30d`, `feature_groups_30d`, `qualifying_events_30d`, `days_since_last_event`
- Billing: `invoices_90d`, `billed_amount_90d`, `bad_invoices_90d`, `failed_payments_90d`
- Support: `tickets_90d`, `escalations_90d`, `avg_csat_90d`, `avg_resolution_hours_90d`
- Target / health: `churn_target`, `adoption_band`, `billing_health`, `support_friction`

## `Fact_CompanyMonthly` — `company_monthly_kpi.csv`

**Grain:** company portfolio × month.

Use primarily for:
- executive time-series validation;
- portfolio KPI trends;
- company-level health counts.

## `Fact_ChurnRisk` — `account_churn_risk.csv`

**Grain:** scored account × snapshot.

Available scoring fields include:
- account profile;
- `net_mrr`, `licensed_seats`;
- `seat_utilization`, `days_since_last_event`, `failed_payments_90d`, `escalations_90d`;
- `churn_probability`, `predicted_churn`, `actual_churn`, `risk_band`, `prediction_outcome`.

**Important:** this export does **not** contain `tickets_90d`, `event_count_30d`, `avg_csat_90d`, or local SHAP values.

## `Fact_ModelPerformance`

Fields:
- model / split / winner;
- ROC-AUC, Average Precision, Precision, Recall, F1;
- threshold;
- confusion matrix counts.

## `Fact_SHAP`

Current fields:
- `feature`
- `mean_abs_shap`

Add `rank` in Power Query after sorting descending.

---

# 2. Key Design Changes from Previous Template

1. Removed unsupported **Expansion MRR / Contraction MRR / MRR Waterfall** because the updated exports do not contain subscription movement history.
2. Page 03 now focuses on **Plan, Billing Frequency, Auto-Renew, Discount, Billed Amount and Revenue Concentration**.
3. Page 02 now uses the richer product fields actually present: `sessions_30d`, `active_users_30d`, `feature_groups_30d`, `qualifying_events_30d`.
4. Page 04 uses **Global SHAP only**. No account-level SHAP visual is shown until a local-SHAP export exists.
5. Retention Center prioritizes by **Expected MRR at Risk = MRR × churn probability**, rather than only High/Critical risk band.

---

# 3. Page 01 — Executive Overview

## Objective
Answer: **How is the SaaS business performing and where is churn pressure emerging?**

## Slicers
- Month
- Region
- Industry
- Company Size
- Plan

## KPI Cards
1. Total MRR
2. Run-rate ARR
3. Active Accounts
4. Forward Churn Rate 30D
5. Average MRR / Account
6. Average Seat Utilization

Latest uploaded-data reference:
- Total MRR: **$133.0K**
- ARR: **$1.60M**
- Active Accounts: **497**
- Forward Churn Rate: **3.6%**
- Avg MRR / Account: **$268**
- Avg Seat Utilization: **56.1%**

## Visuals

### A. Monthly Recurring Revenue Trend
**Type:** Line chart  
**Source:** `Fact_CompanyMonthly`

- Axis: `month_start_date`
- Value: `total_mrr`

### B. Active Accounts vs Forward Churn
**Type:** Line + column chart

- Axis: `month_start_date`
- Column: `active_accounts`
- Line: `forward_churn_rate_30d`

### C. MRR by Plan
**Type:** horizontal bar

- Category: `plan_id`
- Value: Total MRR

### D. Customer Warning Signals
Use:
- `low_adoption_accounts`
- `billing_risk_accounts`
- `high_friction_accounts`

### E. Revenue by Industry
**Type:** horizontal bar

- Category: `industry`
- Value: Total MRR

---

# 4. Page 02 — Customer & Product Health

## Objective
Answer: **Which customer behavior, usage, billing and support signals are deteriorating?**

## Slicers
- Month
- Plan
- Adoption Band
- Billing Health
- Support Friction

Optional:
- Region
- Industry

## KPI Cards
1. Average Seat Utilization
2. Active Users
3. Product Events 30D
4. Sessions 30D
5. Avg Days Since Activity
6. Average CSAT 90D

Latest reference:
- Seat utilization: **56.1%**
- Active users: **12,221**
- Product events: **23,150**
- Sessions: **4,863**
- Avg days since activity: **7.3**
- CSAT: **3.91**

## Visuals

### A. Adoption Band vs Churn
**Type:** column or matrix

- Category: `adoption_band`
- Values: Accounts, Total MRR, Forward Churn Rate

### B. Product Engagement Quality
Use:
- `feature_groups_30d`
- `qualifying_events_30d`
- `active_users_30d`
- `sessions_30d`

### C. Billing Health Distribution
**Type:** horizontal bar

- Category: `billing_health`
- Value: distinct accounts

### D. Support Friction Distribution
**Type:** horizontal bar

- Category: `support_friction`
- Value: distinct accounts

### E. Support Operations
Show:
- tickets_90d
- escalations_90d
- avg_resolution_hours_90d
- failed_payments_90d

---

# 5. Page 03 — Subscription & Revenue

## Objective
Answer: **How is revenue distributed across plans and contract characteristics?**

## Slicers
- Month
- Plan
- Billing Frequency
- Region
- Company Size

## KPI Cards
1. Total MRR
2. Run-rate ARR
3. Auto-Renew Rate
4. Annual Billing Share
5. Billed Amount 90D
6. Average Discount

Latest reference:
- Auto-Renew Rate: **88.3%**
- Annual Billing Share: **41.9%**
- Billed Amount 90D: **$435.6K**
- Average Discount: **3.0%**

## Visuals

### A. Plan Mix & Churn Pressure
**Type:** matrix

Rows:
- `plan_id`

Values:
- Active Accounts
- Total MRR
- Average MRR
- Forward Churn Rate

### B. Billing Frequency Mix
**Type:** matrix / clustered column

Category:
- `billing_frequency`

Values:
- Accounts
- MRR
- Forward Churn Rate

### C. MRR by Plan
Horizontal bar.

### D. Revenue Concentration by Industry
Horizontal bar, Top N optional.

### E. Commercial Quality Signals
Use:
- auto_renew_flag
- billing_frequency
- discount_pct
- bad_invoices_90d

> Do not add Expansion, Contraction, Downgrade, or MRR Movement visuals unless a separate movement mart is created.

---

# 6. Page 04 — Churn Prediction & Explainability

## Objective
Answer:
- **Who is likely to churn?**
- **How much revenue is exposed?**
- **What drives model predictions globally?**
- **How well does the champion model perform?**

## Slicers
- Snapshot Date
- Risk Band
- Plan
- Region
- Industry

## KPI Cards
1. Scored Accounts
2. High + Critical Risk Accounts
3. Average Churn Probability
4. Expected MRR at Risk
5. Average Precision
6. Recall

Latest scoring reference:
- Scored Accounts: **497**
- High + Critical: **10**
- Avg Churn Probability: **4.3%**
- Expected MRR at Risk: **$2.9K**
- Champion: **lightgbm**
- Test ROC-AUC: **0.758**
- Test Average Precision: **0.373**
- Test Precision: **0.818**
- Test Recall: **0.346**
- Test F1: **0.486**

## Visuals

### A. Risk Band Portfolio
**Type:** matrix / column chart

Show:
- account count;
- MRR;
- Expected MRR at Risk;
- average probability.

### B. Global SHAP Top Drivers
**Type:** horizontal bar

- Category: cleaned `feature`
- Value: `mean_abs_shap`
- Filter: rank <= 10

Top exported drivers currently include:
- Event Count 30D: 0.664
- Tenure Days: 0.579
- Days Since Last Event: 0.342
- Tickets 90D: 0.210
- Net Mrr: 0.197
- Qualifying Events 30D: 0.194
- Avg Csat 90D: 0.193
- Sessions 30D: 0.152
- Seat Utilization: 0.147
- Avg Resolution Hours 90D: 0.143

### C. Champion Model Performance
Show:
- ROC-AUC
- Average Precision
- Precision
- Recall
- F1

Filter:
- `is_winner = TRUE`
- `split_name = test`

### D. Prediction Outcomes
Use confusion matrix counts:
- True Negative
- False Positive
- False Negative
- True Positive

### E. Explainability Scope Note
Current export supports **global SHAP only**.

Do not show an account-level SHAP explanation until local SHAP data is exported at:

`account_id × feature`

---

# 7. Page 05 — Retention Center

## Objective
Answer: **Which accounts should Customer Success prioritize under limited capacity?**

## Core Design Principle

Do not rank only by `risk_band`.

The latest dataset contains only **10 High/Critical accounts**, while several larger Low/Medium-risk accounts create greater expected dollar exposure.

Primary prioritization metric:

```DAX
Expected MRR at Risk =
SUMX(
    Fact_ChurnRisk,
    Fact_ChurnRisk[net_mrr] *
    Fact_ChurnRisk[churn_probability]
)
```

For an account row:

`Expected MRR at Risk = net_mrr × churn_probability`

## Slicers
- Priority / Top N
- Risk Band
- Plan
- Main Signal
- Region

## KPI Cards
1. Priority Accounts
2. Priority MRR
3. Expected MRR at Risk
4. Retention Success Assumption
5. Estimated MRR Saved
6. Estimated ARR Saved

Recommended What-if:
- Min: 0%
- Max: 50%
- Step: 5%
- Default: 20%

```DAX
Estimated MRR Saved =
[Expected MRR at Risk] *
[Retention Success Rate Value]
```

```DAX
Estimated ARR Saved =
[Estimated MRR Saved] * 12
```

## Visuals

### A. Retention Scenario Panel
Show:
- Expected MRR at Risk
- Success-rate slider
- Estimated MRR Saved
- Estimated ARR Saved

### B. Priority Design / Revenue Exposure
Explain that ranking is based on expected dollar risk.

### C. Customer Success Priority Queue

Columns:
- Account Name
- Plan
- MRR
- Churn Probability
- Risk Band
- Main Signal
- Recommended Action
- Expected MRR at Risk
- Estimated MRR Saved

Sort:
- `Expected MRR at Risk` descending.

## Main Signal Logic

Because local SHAP is not available, label this field **Rule-Based Main Signal**, not “Top SHAP Driver”.

Suggested rules:
- failed payment > 0 → Billing intervention
- long inactivity → CS outreach
- escalation > 0 → Service recovery
- seat utilization < threshold → Adoption campaign
- otherwise → Account review

---

# 8. Shared DAX

```DAX
Total MRR =
SUM(Fact_AccountMonthly[net_mrr])
```

```DAX
Run Rate ARR =
[Total MRR] * 12
```

```DAX
Active Accounts =
DISTINCTCOUNT(Fact_AccountMonthly[account_id])
```

```DAX
Avg MRR per Account =
DIVIDE([Total MRR], [Active Accounts], 0)
```

```DAX
Forward Churn Rate =
DIVIDE(
    SUM(Fact_AccountMonthly[churn_target]),
    COUNTROWS(Fact_AccountMonthly),
    0
)
```

```DAX
Avg Seat Utilization =
AVERAGE(Fact_AccountMonthly[seat_utilization])
```

```DAX
Auto Renew Rate =
DIVIDE(
    CALCULATE(
        COUNTROWS(Fact_AccountMonthly),
        Fact_AccountMonthly[auto_renew_flag] = TRUE()
    ),
    COUNTROWS(Fact_AccountMonthly),
    0
)
```

```DAX
Avg Churn Probability =
AVERAGE(Fact_ChurnRisk[churn_probability])
```

```DAX
Expected MRR at Risk =
SUMX(
    Fact_ChurnRisk,
    Fact_ChurnRisk[net_mrr] *
    Fact_ChurnRisk[churn_probability]
)
```

---

# 9. Shared Visual Theme

Canvas:
- 1440 × 810

Colors:
- Page: `#08111F`
- Sidebar: `#091523`
- Panel: `#0F1B2D`
- Border: `#22334D`
- Main text: `#EDF4FF`
- Muted: `#8FA5C2`
- Accent: `#54D2D2`
- Secondary accent: `#7C8CFF`
- Low: `#58D68D`
- Medium: `#F5B041`
- High: `#FF8A64`
- Critical: `#FF6B7A`

---

# 10. Recommended Power BI Model

```text
Dim_Date
   1
   |
   * 
Fact_AccountMonthly

Fact_CompanyMonthly
Fact_ChurnRisk
Fact_ModelPerformance
Fact_SHAP
```

`Fact_ModelPerformance` and `Fact_SHAP` remain disconnected analytical tables.

`Fact_ChurnRisk` can remain standalone for latest-snapshot scoring pages, or connect to dedicated account dimensions later if a star schema is added.

---

# 11. Final Storytelling

```text
01 Executive Overview
        ↓
How is the SaaS portfolio performing?

02 Customer & Product Health
        ↓
Which usage, billing and support signals are deteriorating?

03 Subscription & Revenue
        ↓
Where is revenue concentrated and what contract characteristics matter?

04 Churn Prediction & Explainability
        ↓
Who is likely to churn, how well does the model perform, and what drives risk globally?

05 Retention Center
        ↓
Which accounts create the greatest expected revenue exposure and should be prioritized?
```

---

# 12. Validation Notes

1. Use `Fact_CompanyMonthly` as the portfolio-level validation source for Page 01.
2. Use `Fact_AccountMonthly` for segmentable Page 01–03 visuals.
3. Use only `Fact_ChurnRisk` fields that actually exist in the export for Page 04–05.
4. Do not fabricate local SHAP.
5. Do not fabricate MRR expansion/contraction movement.
6. Clearly label Estimated Revenue Saved as a scenario calculation, not causal uplift.

