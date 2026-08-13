from __future__ import annotations

import duckdb
import joblib
import matplotlib.pyplot as plt
import pandas as pd
import shap

from common import ROOT, load_config, resolve


def main() -> None:
    cfg = load_config()
    artifact = joblib.load(ROOT / "models" / "churn_model.joblib")
    con = duckdb.connect(str(resolve(cfg["project"]["database_path"])), read_only=True)
    try:
        df = con.execute(
            "SELECT * FROM mart.ml_churn_features WHERE snapshot_date >= ? ORDER BY snapshot_date, account_id",
            [cfg["model"]["test_start"]],
        ).df()
    finally:
        con.close()

    sample_size = min(int(cfg["model"].get("shap_sample_size", 1000)), len(df))
    x = df[artifact["features"]].sample(sample_size, random_state=cfg["project"]["random_seed"])
    transformed = artifact["preprocessor"].transform(x)
    names = artifact["preprocessor"].get_feature_names_out()
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    explainer = shap.TreeExplainer(artifact["model"])
    values = explainer.shap_values(transformed)
    if isinstance(values, list):
        values = values[-1]

    figure_dir = ROOT / "reports" / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)
    shap.summary_plot(values, transformed, feature_names=names, max_display=20, show=False)
    plt.tight_layout()
    plt.savefig(figure_dir / "shap_summary.png", dpi=180, bbox_inches="tight")
    plt.close()

    importance = (
        pd.DataFrame({"feature": names, "mean_abs_shap": abs(values).mean(axis=0)})
        .sort_values("mean_abs_shap", ascending=False)
        .reset_index(drop=True)
    )
    importance.to_csv(ROOT / "reports" / "shap_importance.csv", index=False)
    print("\nTop SHAP features")
    print(importance.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
