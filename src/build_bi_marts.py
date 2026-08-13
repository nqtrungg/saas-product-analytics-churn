from __future__ import annotations

import json

import duckdb
import pandas as pd

from common import ROOT, load_config, resolve


def metric_rows(metrics: dict) -> pd.DataFrame:
    rows = []
    winner = metrics["winner"]
    for model_name, model_results in metrics["models"].items():
        for split_name, split_results in model_results.items():
            confusion = split_results["confusion_matrix"]
            tn, fp = confusion[0]
            fn, tp = confusion[1]
            rows.append(
                {
                    "model_name": model_name,
                    "split_name": split_name,
                    "is_winner": model_name == winner,
                    "row_count": metrics["splits"].get(split_name),
                    "target_rate": metrics.get("target_rate", {}).get(split_name),
                    "roc_auc": split_results["roc_auc"],
                    "average_precision": split_results["average_precision"],
                    "precision": split_results["precision"],
                    "recall": split_results["recall"],
                    "f1": split_results["f1"],
                    "decision_threshold": split_results["threshold"],
                    "true_negative": tn,
                    "false_positive": fp,
                    "false_negative": fn,
                    "true_positive": tp,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    cfg = load_config()
    target = cfg["features"]["target_column"]
    horizon = int(cfg["features"]["label_horizon_days"])
    database_path = resolve(cfg["project"]["database_path"])
    predictions_path = ROOT / "reports" / "test_predictions.csv"
    metrics_path = ROOT / "reports" / "metrics.json"
    for path in [database_path, predictions_path, metrics_path]:
        if not path.exists():
            raise FileNotFoundError(f"Missing {path.relative_to(ROOT)}. Run the earlier pipeline stages first.")

    predictions = pd.read_csv(predictions_path, parse_dates=["snapshot_date"])
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    performance = metric_rows(metrics)

    con = duckdb.connect(str(database_path))
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS bi")
        con.execute(
            f"""
            CREATE OR REPLACE TABLE bi.account_monthly_kpi AS
            SELECT
                account_id,
                snapshot_date AS month_end_date,
                date_trunc('month', snapshot_date)::DATE AS month_start_date,
                region, industry, company_size_band, acquisition_channel,
                plan_id, billing_frequency, licensed_seats, discount_pct,
                net_mrr, auto_renew_flag, tenure_days,
                active_user_count, activated_user_count, seat_utilization,
                event_count_30d, active_users_30d, sessions_30d,
                feature_groups_30d, qualifying_events_30d, days_since_last_event,
                invoices_90d, billed_amount_90d, bad_invoices_90d, failed_payments_90d,
                tickets_90d, escalations_90d, avg_csat_90d, avg_resolution_hours_90d,
                {target} AS churn_target,
                CASE
                    WHEN seat_utilization < 0.25 OR days_since_last_event > 21 THEN 'Low adoption'
                    WHEN seat_utilization < 0.60 OR days_since_last_event > 10 THEN 'Medium adoption'
                    ELSE 'High adoption'
                END AS adoption_band,
                CASE WHEN failed_payments_90d > 0 OR bad_invoices_90d > 0
                    THEN 'Billing risk' ELSE 'Healthy billing' END AS billing_health,
                CASE
                    WHEN escalations_90d > 0 OR coalesce(avg_csat_90d, 5) < 3 THEN 'High friction'
                    WHEN tickets_90d > 2 OR coalesce(avg_csat_90d, 5) < 4 THEN 'Medium friction'
                    ELSE 'Low friction'
                END AS support_friction
            FROM mart.ml_churn_features
            """
        )
        con.execute(
            f"""
            CREATE OR REPLACE TABLE bi.company_monthly_kpi AS
            SELECT
                month_start_date,
                month_end_date,
                count(DISTINCT account_id) AS active_accounts,
                sum(net_mrr) AS total_mrr,
                sum(net_mrr) * 12 AS run_rate_arr,
                avg(net_mrr) AS average_mrr_per_account,
                sum(licensed_seats) AS licensed_seats,
                sum(active_user_count) AS active_users,
                sum(event_count_30d) AS product_events_30d,
                avg(seat_utilization) AS average_seat_utilization,
                sum(failed_payments_90d) AS failed_payments_90d,
                sum(tickets_90d) AS tickets_90d,
                sum(escalations_90d) AS escalations_90d,
                avg(avg_csat_90d) AS average_csat_90d,
                sum(churn_target) AS accounts_churning_next_{horizon}d,
                avg(churn_target) AS forward_churn_rate_{horizon}d,
                count(*) FILTER (WHERE adoption_band = 'Low adoption') AS low_adoption_accounts,
                count(*) FILTER (WHERE billing_health = 'Billing risk') AS billing_risk_accounts,
                count(*) FILTER (WHERE support_friction = 'High friction') AS high_friction_accounts
            FROM bi.account_monthly_kpi
            GROUP BY month_start_date, month_end_date
            ORDER BY month_start_date
            """
        )

        con.register("prediction_input", predictions)
        con.register("performance_input", performance)
        con.execute(
            f"""
            CREATE OR REPLACE TABLE bi.account_churn_risk AS
            SELECT
                p.account_id,
                p.snapshot_date::DATE AS snapshot_date,
                a.account_name, a.region, a.industry, a.company_size_band, a.acquisition_channel,
                k.plan_id, k.net_mrr, k.licensed_seats, k.seat_utilization, k.days_since_last_event,
                k.failed_payments_90d, k.escalations_90d,
                p.churn_probability,
                p.prediction AS predicted_churn,
                p.{target} AS actual_churn,
                CASE
                    WHEN p.churn_probability >= 0.75 THEN 'Critical'
                    WHEN p.churn_probability >= 0.50 THEN 'High'
                    WHEN p.churn_probability >= 0.25 THEN 'Medium'
                    ELSE 'Low'
                END AS risk_band,
                CASE
                    WHEN p.prediction = 1 AND p.{target} = 1 THEN 'True positive'
                    WHEN p.prediction = 1 AND p.{target} = 0 THEN 'False positive'
                    WHEN p.prediction = 0 AND p.{target} = 1 THEN 'False negative'
                    ELSE 'True negative'
                END AS prediction_outcome
            FROM prediction_input p
            LEFT JOIN dw.dim_account a USING (account_id)
            LEFT JOIN bi.account_monthly_kpi k
              ON p.account_id = k.account_id AND p.snapshot_date::DATE = k.month_end_date
            """
        )
        con.execute("CREATE OR REPLACE TABLE bi.model_performance AS SELECT * FROM performance_input")
        con.unregister("prediction_input")
        con.unregister("performance_input")

        checks = con.execute(
            """
            SELECT 'account_monthly_duplicate_key' check_name, count(*) issue_count
            FROM (SELECT account_id, month_end_date, count(*) n FROM bi.account_monthly_kpi GROUP BY 1,2 HAVING count(*) > 1)
            UNION ALL
            SELECT 'risk_probability_out_of_range', count(*) FROM bi.account_churn_risk WHERE churn_probability NOT BETWEEN 0 AND 1
            UNION ALL
            SELECT 'model_metric_out_of_range', count(*) FROM bi.model_performance
            WHERE roc_auc NOT BETWEEN 0 AND 1 OR average_precision NOT BETWEEN 0 AND 1
               OR precision NOT BETWEEN 0 AND 1 OR recall NOT BETWEEN 0 AND 1 OR f1 NOT BETWEEN 0 AND 1
            """
        ).df()
        print("\nPower BI mart checks")
        print(checks.to_string(index=False))
        if int(checks.issue_count.sum()) > 0:
            raise RuntimeError("Power BI mart quality checks failed")

        export_dir = ROOT / "powerbi" / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        for table in ["account_monthly_kpi", "company_monthly_kpi", "account_churn_risk", "model_performance"]:
            con.execute(
                f"COPY bi.{table} TO '{(export_dir / f'{table}.csv').as_posix()}' (HEADER, DELIMITER ',')"
            )
        print(f"Exported Power BI-ready CSVs to {export_dir.relative_to(ROOT)}")
    finally:
        con.close()


if __name__ == "__main__":
    main()
