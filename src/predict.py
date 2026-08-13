from __future__ import annotations

import argparse

import joblib
import pandas as pd

from common import ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description="Score rows that contain the trained feature columns.")
    parser.add_argument("input_csv")
    parser.add_argument("--output", default="reports/predictions.csv")
    args = parser.parse_args()

    artifact = joblib.load(ROOT / "models" / "churn_model.joblib")
    df = pd.read_csv(args.input_csv)
    missing = sorted(set(artifact["features"]) - set(df.columns))
    if missing:
        raise ValueError("Input is missing model features: " + ", ".join(missing))

    transformed = artifact["preprocessor"].transform(df[artifact["features"]])
    probability = artifact["model"].predict_proba(transformed)[:, 1]
    output = df.copy()
    output["churn_probability"] = probability
    output["prediction"] = (probability >= artifact["threshold"]).astype(int)

    output_path = ROOT / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)
    print(f"Saved {len(output):,} scored rows to {output_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
