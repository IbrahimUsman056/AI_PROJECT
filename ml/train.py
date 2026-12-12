"""
Phase 2 - Train, tune, evaluate and save the early-warning model.

Models compared: Decision Tree (entropy), Random Forest,
Gaussian Naive Bayes, Logistic Regression.

Outputs:
  models/best_model.joblib        final pipeline (fitted on all data)
  models/metrics.json             all metrics, importances, ablation
  models/predictions.csv          out-of-fold risk prediction per student
  docs/model_comparison.csv       comparison table for the report
  docs/decision_tree_rules.txt    readable IF-THEN rules of the tree
  docs/figures/07..09_*.png       charts for the report
"""
import json

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, precision_score,
    recall_score, roc_auc_score,
)
from sklearn.model_selection import (
    GridSearchCV, StratifiedKFold, cross_val_predict, cross_validate,
    train_test_split,
)
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

from config import (
    CATEGORICAL_FEATURES, CLEAN_CSV, FIGURES_DIR, MODELS_DIR, NUMERIC_FEATURES,
    ORDINAL_FEATURES, RANDOM_STATE, REPORTS_DIR, TARGET, read_csv_safe,
)

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES + list(ORDINAL_FEATURES)
EXTRA_LATE_FEATURES = ["final_score", "projects_score"]   # used only in the ablation
SCORING = {"accuracy": "accuracy", "precision": "precision", "recall": "recall",
           "f1": "f1", "roc_auc": "roc_auc"}


# ---------------------------------------------------------------- pipeline
def make_preprocessor(numeric, scale=False):
    """Impute -> (scale) -> encode. Fitted on training data only."""
    numeric_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        numeric_steps.append(("scale", StandardScaler()))

    ordinal_cols = list(ORDINAL_FEATURES)
    return ColumnTransformer(
        transformers=[
            ("num", Pipeline(numeric_steps), numeric),
            ("cat", Pipeline([
                ("impute", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]), CATEGORICAL_FEATURES),
            ("ord", Pipeline([
                ("impute", SimpleImputer(strategy="most_frequent")),
                ("ordinal", OrdinalEncoder(
                    categories=[ORDINAL_FEATURES[c] for c in ordinal_cols],
                    handle_unknown="use_encoded_value", unknown_value=-1)),
            ]), ordinal_cols),
        ],
        verbose_feature_names_out=False,
    )


def build_pipeline(model, numeric=None, scale=False):
    return Pipeline([
        ("prep", make_preprocessor(numeric or NUMERIC_FEATURES, scale)),
        ("model", model),
    ])


def candidate_models():
    """name -> (pipeline, hyper-parameter grid or None)"""
    return {
        "Decision Tree": (
            build_pipeline(DecisionTreeClassifier(
                criterion="entropy", class_weight="balanced",
                random_state=RANDOM_STATE)),
            {"model__max_depth": [3, 4, 5, 6, 8],
             "model__min_samples_leaf": [10, 20, 50]},
        ),
        "Random Forest": (
            build_pipeline(RandomForestClassifier(
                n_estimators=200, class_weight="balanced",
                random_state=RANDOM_STATE, n_jobs=1)),
            {"model__max_depth": [4, 6, 8, 12],
             "model__min_samples_leaf": [5, 10, 20]},
        ),
        "Naive Bayes": (build_pipeline(GaussianNB()), None),
        "Logistic Regression": (
            build_pipeline(LogisticRegression(max_iter=1000, class_weight="balanced"),
                           scale=True),
            None,
        ),
    }


# ----------------------------------------------------------------- helpers
def py(obj):
    """Make numpy values JSON-friendly."""
    if isinstance(obj, dict):
        return {str(k): py(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [py(v) for v in obj]
    if isinstance(obj, np.generic):
        return obj.item()
    return obj


def test_metrics(y_true, y_pred, y_prob):
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred),
        "recall": recall_score(y_true, y_pred),
        "f1": f1_score(y_true, y_pred),
        "roc_auc": roc_auc_score(y_true, y_prob),
    }


def top_importances(pipeline, n=10):
    names = pipeline.named_steps["prep"].get_feature_names_out()
    values = pipeline.named_steps["model"].feature_importances_
    order = np.argsort(values)[::-1][:n]
    return [{"feature": str(names[i]), "importance": float(values[i])} for i in order]


def save_fig(fig, name):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=150)
    plt.close(fig)
    print(f"Saved figure: {name}")


# ------------------------------------------------------------------- charts
def plot_confusion(cm, title, filename):
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.imshow(cm, cmap="Blues")
    labels = ["Not At Risk", "At Risk"]
    ax.set_xticks([0, 1], labels)
    ax.set_yticks([0, 1], labels)
    ax.set(xlabel="Predicted", ylabel="Actual", title=title)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, int(cm[i][j]), ha="center", va="center", fontsize=14,
                    color="white" if cm[i][j] > np.max(cm) / 2 else "black")
    save_fig(fig, filename)


def plot_importance(items, filename):
    items = items[::-1]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh([i["feature"] for i in items], [i["importance"] for i in items],
            color="#1565c0")
    ax.set(title="Random Forest - Top Feature Importances", xlabel="Importance")
    save_fig(fig, filename)


def plot_comparison(table, filename):
    metrics = ["cv_accuracy", "cv_recall", "cv_f1"]
    x = np.arange(len(table))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for k, metric in enumerate(metrics):
        ax.bar(x + (k - 1) * 0.25, table[metric], width=0.25,
               label=metric.replace("cv_", "").upper())
    ax.set_xticks(x, table["model"], rotation=15)
    ax.set(ylim=(0, 1), title="Model Comparison (10-fold CV on training data)")
    ax.legend()
    save_fig(fig, filename)


# --------------------------------------------------------------------- main
def main():
    df = read_csv_safe(CLEAN_CSV)
    X, y = df[FEATURES], df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y)
    print(f"Train: {len(X_train)}  Test: {len(X_test)}  "
          f"At-risk share (train): {y_train.mean():.1%}")

    skf5 = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    skf10 = StratifiedKFold(10, shuffle=True, random_state=RANDOM_STATE)

    results, fitted = {}, {}
    for name, (pipe, grid) in candidate_models().items():
        print(f"\n--- {name} ---")
        best_params = {}
        if grid:
            print("Tuning with GridSearchCV (this can take a minute)...")
            search = GridSearchCV(pipe, grid, cv=skf5, scoring="f1", n_jobs=-1)
            search.fit(X_train, y_train)
            pipe, best_params = search.best_estimator_, search.best_params_
            print("Best params:", best_params)
        else:
            pipe.fit(X_train, y_train)

        cv = cross_validate(pipe, X_train, y_train, cv=skf10, scoring=SCORING, n_jobs=-1)
        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]

        results[name] = {
            "best_params": best_params,
            "cv": {m: {"mean": cv[f"test_{m}"].mean(), "std": cv[f"test_{m}"].std()}
                   for m in SCORING},
            "test": test_metrics(y_test, y_pred, y_prob),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        }
        fitted[name] = pipe
        print(f"CV F1 {results[name]['cv']['f1']['mean']:.3f} | "
              f"Test accuracy {results[name]['test']['accuracy']:.3f}")

    # ---- comparison table
    rows = []
    for name, r in results.items():
        rows.append({
            "model": name,
            "cv_accuracy": r["cv"]["accuracy"]["mean"],
            "cv_precision": r["cv"]["precision"]["mean"],
            "cv_recall": r["cv"]["recall"]["mean"],
            "cv_f1": r["cv"]["f1"]["mean"],
            "cv_f1_std": r["cv"]["f1"]["std"],
            "cv_roc_auc": r["cv"]["roc_auc"]["mean"],
            "test_accuracy": r["test"]["accuracy"],
            "test_precision": r["test"]["precision"],
            "test_recall": r["test"]["recall"],
            "test_f1": r["test"]["f1"],
            "test_roc_auc": r["test"]["roc_auc"],
        })
    table = pd.DataFrame(rows).round(4)
    print("\n=== MODEL COMPARISON ===")
    print(table.to_string(index=False))
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(REPORTS_DIR / "model_comparison.csv", index=False)

    best_name = table.sort_values("cv_f1", ascending=False).iloc[0]["model"]
    print(f"\nBest model (highest CV F1 for At Risk): {best_name}")

    # ---- charts
    plot_comparison(table, "09_model_comparison.png")
    plot_confusion(np.array(results[best_name]["confusion_matrix"]),
                   f"Confusion Matrix - {best_name} (test set)", "07_confusion_matrix.png")
    rf_importance = top_importances(fitted["Random Forest"])
    plot_importance(rf_importance, "08_feature_importance.png")

    # ---- readable Decision Tree rules
    dt = fitted["Decision Tree"]
    names = list(dt.named_steps["prep"].get_feature_names_out())
    rules = export_text(dt.named_steps["model"], feature_names=names, max_depth=4)
    header = ("Decision Tree rules (class 0 = Not At Risk, class 1 = At Risk)\n"
              f"parent_education encoding: {ORDINAL_FEATURES['parent_education']} -> 0..4\n"
              f"family_income encoding: {ORDINAL_FEATURES['family_income']} -> 0..2\n\n")
    (REPORTS_DIR / "decision_tree_rules.txt").write_text(header + rules, encoding="utf-8")

    # ---- ablation: what happens if late-semester columns are added?
    print("\n=== ABLATION (adds final_score + projects_score) ===")
    extended = [c for c in FEATURES] + EXTRA_LATE_FEATURES
    late_model = clone(fitted["Random Forest"]).set_params(
        prep=make_preprocessor(NUMERIC_FEATURES + EXTRA_LATE_FEATURES))
    late_cv = cross_validate(late_model, df.loc[X_train.index, extended], y_train,
                             cv=skf10, scoring=SCORING, n_jobs=-1)
    ablation = {
        "early_warning_random_forest": results["Random Forest"]["cv"],
        "with_late_features_random_forest": {
            m: {"mean": late_cv[f"test_{m}"].mean(), "std": late_cv[f"test_{m}"].std()}
            for m in SCORING},
    }
    print(f"Early-warning RF  CV accuracy: {ablation['early_warning_random_forest']['accuracy']['mean']:.3f}")
    print(f"With late features CV accuracy: {ablation['with_late_features_random_forest']['accuracy']['mean']:.3f}")

    # ---- final model on ALL data + honest out-of-fold predictions
    final_model = clone(fitted[best_name]).fit(X, y)
    oof_prob = cross_val_predict(clone(fitted[best_name]), X, y, cv=skf10,
                                 method="predict_proba", n_jobs=-1)[:, 1]
    predictions = pd.DataFrame({
        "student_id": df["student_id"],
        "model_name": best_name,
        "risk_probability": oof_prob.round(4),
        "predicted_at_risk": (oof_prob >= 0.5).astype(int),
        "actual_at_risk": y.values,
    })
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(MODELS_DIR / "predictions.csv", index=False)
    joblib.dump(final_model, MODELS_DIR / "best_model.joblib")

    # ---- Logistic Regression coefficients (for explanations on the website)
    lr_final = (final_model if best_name == "Logistic Regression"
                else clone(fitted["Logistic Regression"]).fit(X, y))
    lr_names = lr_final.named_steps["prep"].get_feature_names_out()
    lr_coef = lr_final.named_steps["model"].coef_[0]
    logistic_coefficients = sorted(
        ({"feature": str(n), "coefficient": float(c)} for n, c in zip(lr_names, lr_coef)),
        key=lambda item: abs(item["coefficient"]), reverse=True)
    
    metrics = {
        "best_model": best_name,
        "selection_metric": "10-fold CV F1 (At Risk class)",
        "n_students": len(df),
        "class_balance": {"at_risk": int(y.sum()), "not_at_risk": int((1 - y).sum())},
        "features": {"numeric": NUMERIC_FEATURES, "categorical": CATEGORICAL_FEATURES,
                     "ordinal": ORDINAL_FEATURES},
        "models": results,
        "feature_importance": {
            "random_forest": rf_importance,
            "decision_tree": top_importances(dt),
        },
        "ablation": ablation,
        "logistic_coefficients": logistic_coefficients,
    }
    (MODELS_DIR / "metrics.json").write_text(json.dumps(py(metrics), indent=2), encoding="utf-8")

    print(f"\nSaved: models/best_model.joblib, models/metrics.json, models/predictions.csv")
    print("Saved: docs/model_comparison.csv, docs/decision_tree_rules.txt")


if __name__ == "__main__":
    main()