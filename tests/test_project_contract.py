from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_required_raw_tables_exist():
    expected = {
        "accounts.parquet",
        "users.parquet",
        "plans.parquet",
        "subscriptions.parquet",
        "invoices.parquet",
        "payment_attempts.parquet",
        "product_events.parquet",
        "support_tickets.parquet",
        "churn_events.parquet",
    }
    assert expected.issubset({p.name for p in (ROOT / "data" / "raw").glob("*.parquet")})


def test_scope_target_is_30_day_churn():
    cfg = yaml.safe_load((ROOT / "config" / "project.yaml").read_text(encoding="utf-8"))
    assert cfg["features"]["label_horizon_days"] == 30
    assert cfg["features"]["target_column"] == "churn_30d"


def test_pipeline_entrypoints_exist():
    for name in ["build_warehouse.py", "train.py", "explain.py", "build_bi_marts.py", "run_pipeline.py"]:
        assert (ROOT / "src" / name).exists()
