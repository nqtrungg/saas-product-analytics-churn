CREATE SCHEMA IF NOT EXISTS dw;

CREATE OR REPLACE TABLE dw.dim_account AS
SELECT account_id, account_name, signup_at, country, region, industry,
       company_size_band, acquisition_channel, initial_employee_count
FROM raw.accounts WHERE NOT is_internal;

CREATE OR REPLACE TABLE dw.dim_user AS SELECT * FROM raw.users;
CREATE OR REPLACE TABLE dw.dim_plan AS SELECT * FROM raw.plans;
CREATE OR REPLACE TABLE dw.fact_subscription_episode AS SELECT * FROM raw.subscriptions;
CREATE OR REPLACE TABLE dw.fact_invoice AS SELECT * FROM raw.invoices;
CREATE OR REPLACE TABLE dw.fact_payment_attempt AS SELECT * FROM raw.payment_attempts;
CREATE OR REPLACE TABLE dw.fact_product_event AS SELECT * FROM raw.product_events;
CREATE OR REPLACE TABLE dw.fact_support_ticket AS SELECT * FROM raw.support_tickets;
CREATE OR REPLACE TABLE dw.fact_churn_event AS SELECT * FROM raw.churn_events;

CREATE OR REPLACE TABLE dw.dim_date AS
SELECT d::DATE AS date_key, year(d) AS year, quarter(d) AS quarter,
       month(d) AS month, monthname(d) AS month_name, week(d) AS week
FROM generate_series(DATE '2023-01-01', DATE '2026-03-31', INTERVAL 1 DAY) t(d);
