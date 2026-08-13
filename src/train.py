from __future__ import annotations

import json

import duckdb
import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, early_stopping, log_evaluation
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from common import ROOT, load_config, resolve

ID_COLUMNS = ["account_id", "snapshot_date"]


def classification_metrics(y_true, probability, threshold: float) -> dict:
    prediction = (probability >= threshold).astype(int)
    return {
        "roc_auc": float(roc_auc_score(y_true, probability)),
        "average_precision": float(average_precision_score(y_true, probability)),
        "precision": float(precision_score(y_true, prediction, zero_division=0)),
        "recall": float(recall_score(y_true, prediction, zero_division=0)),
        "f1": float(f1_score(y_true, prediction, zero_division=0)),
        "threshold": float(threshold),
        "confusion_matrix": confusion_matrix(y_true, prediction).tolist(),
    }


def threshold_by_f1(y_true, probability) -> float:
    candidates = np.linspace(0.05, 0.95, 181)
    return float(max(candidates, key=lambda t: f1_score(y_true, probability >= t, zero_division=0)))


def main() -> None:
    cfg = load_config()
    target = cfg["features"]["target_column"]

    con = duckdb.connect(str(resolve(cfg["project"]["database_path"])), read_only=True)
    try:
        df = con.execute("SELECT * FROM mart.ml_churn_features ORDER BY snapshot_date, account_id").df()
    finally:
        con.close()

    validation_start = pd.Timestamp(cfg["model"]["validation_start"])
    test_start = pd.Timestamp(cfg["model"]["test_start"])
    train = df[df.snapshot_date < validation_start].copy()
    valid = df[(df.snapshot_date >= validation_start) & (df.snapshot_date < test_start)].copy()
    holdout = df[df.snapshot_date >= test_start].copy()

    for split_name, split in {"train": train, "validation": valid, "test": holdout}.items():
        if split.empty or split[target].nunique() < 2:
            raise RuntimeError(f"{split_name} split must contain both target classes")

    features = [c for c in df.columns if c not in ID_COLUMNS + [target]]
    categorical = [c for c in features if not pd.api.types.is_numeric_dtype(df[c])]
    numeric = [c for c in features if c not in categorical]

    preprocessor = ColumnTransformer(
        [
            (
                "num",
                Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="median")),
                        ("scale", StandardScaler()),
                    ]
                ),
                numeric,
            ),
            (
                "cat",
                Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            ),
        ]
    )

    x_train = preprocessor.fit_transform(train[features])
    x_valid = preprocessor.transform(valid[features])
    x_test = preprocessor.transform(holdout[features])

    positive = int(train[target].sum())
    negative = len(train) - positive
    class_ratio = negative / max(positive, 1)
    seed = cfg["project"]["random_seed"]

    models = {
        "xgboost": XGBClassifier(
            n_estimators=600,
            max_depth=4,
            learning_rate=0.04,
            subsample=0.8,
            colsample_bytree=0.8,
            eval_metric="aucpr",
            scale_pos_weight=class_ratio,
            random_state=seed,
            n_jobs=-1,
        ),
        "lightgbm": LGBMClassifier(
            n_estimators=1000,
            num_leaves=31,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.8,
            class_weight="balanced",
            random_state=seed,
            verbosity=-1,
            n_jobs=-1,
        ),
    }

    results: dict[str, dict] = {}
    fitted: dict[str, object] = {}
    for name, model in models.items():
        print(f"Training {name}")
        if name == "lightgbm":
            model.fit(
                x_train,
                train[target],
                eval_set=[(x_valid, valid[target])],
                callbacks=[early_stopping(75, verbose=False), log_evaluation(0)],
            )
        else:
            model.fit(x_train, train[target], eval_set=[(x_valid, valid[target])], verbose=False)

        validation_probability = model.predict_proba(x_valid)[:, 1]
        threshold = threshold_by_f1(valid[target], validation_probability)
        test_probability = model.predict_proba(x_test)[:, 1]
        results[name] = {
            "validation": classification_metrics(valid[target], validation_probability, threshold),
            "test": classification_metrics(holdout[target], test_probability, threshold),
        }
        fitted[name] = model

    primary_metric = cfg["model"]["primary_metric"]
    winner = max(results, key=lambda name: results[name]["validation"][primary_metric])
    winning_model = fitted[winner]
    artifact = {
        "preprocessor": preprocessor,
        "model": winning_model,
        "features": features,
        "threshold": results[winner]["validation"]["threshold"],
        "model_name": winner,
        "target_column": target,
        "label_horizon_days": cfg["features"]["label_horizon_days"],
    }

    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    joblib.dump(artifact, ROOT / "models" / "churn_model.joblib")

    report = {
        "winner": winner,
        "target": target,
        "label_horizon_days": cfg["features"]["label_horizon_days"],
        "splits": {"train": len(train), "validation": len(valid), "test": len(holdout)},
        "target_rate": {
            "train": float(train[target].mean()),
            "validation": float(valid[target].mean()),
            "test": float(holdout[target].mean()),
        },
        "models": results,
    }
    (ROOT / "reports" / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    scored = holdout[ID_COLUMNS + [target]].copy()
    scored["churn_probability"] = winning_model.predict_proba(x_test)[:, 1]
    scored["prediction"] = (scored.churn_probability >= artifact["threshold"]).astype(int)
    scored.to_csv(ROOT / "reports" / "test_predictions.csv", index=False)

    print(json.dumps({"winner": winner, "target": target, "test": results[winner]["test"]}, indent=2))


if __name__ == "__main__":
    main()
