"""
Phase 3 - Create the tables and load data into SQL Server.

Loads:
  Students      <- data/students_clean.csv
  Predictions   <- models/predictions.csv   (out-of-fold predictions)
  ModelMetrics  <- models/metrics.json

Run again at any time: the schema is dropped and recreated first.
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "ml"))
from config import CLEAN_CSV, MODELS_DIR, read_csv_safe, risk_level  # noqa: E402

load_dotenv(ROOT / ".env")


def get_engine():
    url = URL.create(
        "mssql+pymssql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_SERVER"),
        port=int(os.getenv("DB_PORT", "1433")),
        database=os.getenv("DB_NAME"),
    )
    return create_engine(url)


def run_schema(conn):
    """Execute schema.sql one statement at a time."""
    sql = (ROOT / "database" / "schema.sql").read_text(encoding="utf-8")
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    for statement in statements:
        conn.execute(text(statement))
    print(f"Schema created ({len(statements)} statements).")


def load_students(conn):
    df = read_csv_safe(CLEAN_CSV)
    df.to_sql("Students", conn, if_exists="append", index=False)
    print(f"Students loaded: {len(df)}")


def load_predictions(conn):
    df = pd.read_csv(MODELS_DIR / "predictions.csv")
    df["risk_level"] = df["risk_probability"].apply(risk_level)
    df = df[["student_id", "model_name", "risk_probability",
             "predicted_at_risk", "risk_level"]]
    df.to_sql("Predictions", conn, if_exists="append", index=False)
    print(f"Predictions loaded: {len(df)}")
    print(df["risk_level"].value_counts().to_string())


def load_model_metrics(conn):
    metrics = json.loads((MODELS_DIR / "metrics.json").read_text(encoding="utf-8"))
    rows = []
    for name, r in metrics["models"].items():
        rows.append({
            "model_name": name,
            "is_selected": int(name == metrics["best_model"]),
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
            "confusion_matrix_json": json.dumps(r["confusion_matrix"]),
            "best_params_json": json.dumps(r["best_params"]),
        })
    pd.DataFrame(rows).to_sql("ModelMetrics", conn, if_exists="append", index=False)
    print(f"ModelMetrics loaded: {len(rows)}")


def verify(conn):
    print("\n=== Verification ===")
    for table in ("Students", "Predictions", "ModelMetrics"):
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        print(f"{table}: {count} rows")
    rows = conn.execute(text("""
        SELECT s.department, COUNT(*) AS students,
               ROUND(AVG(CAST(p.predicted_at_risk AS FLOAT)) * 100, 1) AS predicted_risk_pct
        FROM Students s JOIN Predictions p ON p.student_id = s.student_id
        GROUP BY s.department ORDER BY s.department
    """)).fetchall()
    print("\nDepartment | students | predicted at-risk %")
    for row in rows:
        print(f"{row[0]:<12} {row[1]:<9} {row[2]}")


def main():
    engine = get_engine()
    with engine.begin() as conn:      # one transaction: all or nothing
        run_schema(conn)
        load_students(conn)
        load_predictions(conn)
        load_model_metrics(conn)
        verify(conn)
    print("\nDatabase ready.")


if __name__ == "__main__":
    main()