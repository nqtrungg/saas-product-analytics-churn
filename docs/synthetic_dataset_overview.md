# Upstream Synthetic Dataset Overview

## Separate dataset-engineering repository

The source data is generated in a dedicated public repository:

**FlowDesk SaaS Synthetic Dataset Generator**  
https://github.com/nqtrungg/saas-product-analytics-churn-synthetic-dataset

The upstream repository owns dataset engineering. This repository owns downstream analytics and Data Science.

```text
Synthetic Dataset Repository
        │
        │  9 validated Parquet tables
        ▼
SaaS Product Analytics & Churn Prediction
        │
        ├─ DuckDB warehouse
        ├─ Point-in-time feature mart
        ├─ XGBoost / LightGBM
        ├─ SHAP
        └─ Power BI
```

## Generation strategy

The upstream project uses a **distribution-informed hybrid synthetic approach**.

Public SaaS CSVs are used to calibrate aggregate patterns such as:

- industry and company-size mix;
- acquisition channels;
- plan and billing-frequency distributions;
- product-usage frequency;
- support patterns;
- aggregate churn-reason patterns.

FlowDesk identities, timestamps, subscription episodes, invoices, payments, product events, support tickets, and churn events are generated from scratch.

## Public calibration inputs

| Public file | Calibration purpose |
|---|---|
| `accounts.csv` | industry, country, acquisition channel, company size |
| `subscriptions.csv` | plan and billing-frequency mix |
| `feature_usage.csv` | usage and feature patterns |
| `support_tickets.csv` | ticket priority and support behavior |
| `churn_events.csv` | aggregate churn-reason patterns |

Public customer rows, timestamps, and labels are not copied into the generated FlowDesk analytical data.

## Generated tables

| Table | Grain | Purpose |
|---|---|---|
| `accounts` | account | firmographic and acquisition profile |
| `users` | user | invitation, activation, role, status |
| `plans` | plan version | pricing, seats, feature configuration |
| `subscriptions` | subscription episode | trial, paid, upgrades, downgrades, cancellation |
| `churn_events` | churn event | effective churn timing |
| `invoices` | invoice | billing periods and invoice outcomes |
| `payment_attempts` | payment attempt | collection success/failure/recovery |
| `product_events` | event | sessions, features, product activity |
| `support_tickets` | ticket | support demand, escalation, satisfaction |

## Relational structure

```text
accounts
  ├── users
  ├── subscriptions ── plans
  │      ├── invoices ── payment_attempts
  │      └── churn_events
  ├── product_events ── users
  └── support_tickets
```

## Temporal and business logic

The generator models relationships rather than sampling tables independently. Examples include:

- non-overlapping subscription episodes;
- valid trial/paid/churn/reactivation sequences;
- billing schedules by billing frequency;
- payment retries and recovery;
- product events limited to eligible account/user lifetimes;
- ticket response/resolution chronology;
- churn represented by effective termination rather than cancellation request date.

## Validation

The upstream pipeline validates:

- schema contracts;
- primary keys;
- foreign keys;
- allowed values;
- subscription continuity;
- invoice/payment reconciliation;
- product-event ownership and activity windows;
- support chronology;
- leakage controls;
- cross-domain business rules.

## Leakage-conscious simulation

Internal latent variables used to make the simulation realistic are not exposed as downstream analytical features.

The churn model therefore receives observable behavior—not hidden churn propensity used by the generator.

## Handoff to this repository

```text
saas-product-analytics-churn-synthetic-dataset
└── data/raw/generated/*.parquet
              │
              ▼
saas-product-analytics-churn
└── data/raw/*.parquet
```

The nine Parquet files are treated as immutable upstream inputs.

## Appropriate interpretation

Synthetic data is appropriate for demonstrating:

- SQL transformation;
- dimensional modeling;
- temporal feature engineering;
- machine learning;
- explainability;
- Power BI;
- reproducible portfolio workflows.

Model performance on synthetic data must not be presented as expected performance on real customer data.
