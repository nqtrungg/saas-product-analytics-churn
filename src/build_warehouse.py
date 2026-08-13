from __future__ import annotations

import duckdb

from common import ROOT, load_config, resolve


def render(name: str, values: dict) -> str:
    return (ROOT / "sql" / name).read_text(encoding="utf-8").format(**values)


def main() -> None:
    cfg = load_config()
    database_path = resolve(cfg["project"]["database_path"])
    database_path.parent.mkdir(parents=True, exist_ok=True)
    values = {
        "raw": resolve(cfg["project"]["raw_data_path"]).as_posix(),
        **cfg["features"],
    }

    con = duckdb.connect(str(database_path))
    try:
        for sql_file in ["01_sources.sql", "02_warehouse.sql", "03_feature_mart.sql"]:
            print(f"Running {sql_file}")
            con.execute(render(sql_file, values))

        checks = con.execute(render("04_quality_checks.sql", values)).df()
        print("\nData quality checks")
        print(checks.to_string(index=False))
        if int(checks["issue_count"].sum()) > 0:
            raise RuntimeError("Data quality checks failed")

        target = cfg["features"]["target_column"]
        summary = con.execute(
            f"""
            SELECT count(*) AS row_count,
                   count(DISTINCT account_id) AS accounts,
                   min(snapshot_date) AS first_snapshot,
                   max(snapshot_date) AS last_snapshot,
                   avg({target}) AS churn_rate
            FROM mart.ml_churn_features
            """
        ).df()
        print("\nFeature mart summary")
        print(summary.to_string(index=False))
    finally:
        con.close()


if __name__ == "__main__":
    main()
