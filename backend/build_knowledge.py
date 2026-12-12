"""
Phase 4 - Run the knowledge base over all departments and students and
store the results in SQL Server (DepartmentQuality and Recommendations tables).

Run from the project root:   py -m backend.build_knowledge
Run again whenever data, predictions or thresholds change.
"""
import json

import pandas as pd
from sqlalchemy import text

from backend.db import engine
from backend.rules import evaluate_department, student_recommendations

FLOAT_COLS = ["attendance", "midterm_score", "assignments_avg", "quizzes_avg",
              "participation_score", "study_hours_per_week", "sleep_hours",
              "risk_probability"]

STUDENT_FACT_COLS = ["student_id", "attendance", "midterm_score", "assignments_avg",
                     "quizzes_avg", "participation_score", "study_hours_per_week",
                     "stress_level", "sleep_hours", "internet_access",
                     "risk_probability", "risk_level"]


def load_frame(conn):
    df = pd.read_sql(text("""
        SELECT s.*, p.risk_probability, p.risk_level
        FROM Students s JOIN Predictions p ON p.student_id = s.student_id
    """), conn)
    df[FLOAT_COLS] = df[FLOAT_COLS].astype(float)
    df["at_risk"] = df["at_risk"].astype(int)
    df["stress_level"] = df["stress_level"].astype(int)
    return df


def build_departments(df):
    dept_rows, recs = [], []
    for dept, g in df.groupby("department"):
        facts = {
            "at_risk_rate": g["at_risk"].mean() * 100,
            "avg_attendance": g["attendance"].mean(),
            "avg_participation": g["participation_score"].mean(),
            "avg_stress": g["stress_level"].mean(),
            "avg_study_hours": g["study_hours_per_week"].mean(),
        }
        result = evaluate_department(facts)
        dept_rows.append({
            "department": dept,
            "students": len(g),
            "at_risk_rate": round(facts["at_risk_rate"], 2),
            "avg_attendance": round(facts["avg_attendance"], 2),
            "avg_participation": round(facts["avg_participation"], 2),
            "avg_study_hours": round(facts["avg_study_hours"], 2),
            "avg_stress": round(facts["avg_stress"], 2),
            "status": result["status"],
            "alerts_json": json.dumps(result["alerts"]),
        })
        for alert in result["alerts"]:
            recs.append({"target_type": "department", "target_id": dept,
                         "rule_id": alert["rule_id"], "message": alert["message"]})
        print(f"{dept:<12} {result['status']:<9} alerts: "
              f"{[a['alert'] for a in result['alerts']]}")
    return dept_rows, recs


def build_students(df):
    recs = []
    for facts in df[STUDENT_FACT_COLS].to_dict("records"):
        for item in student_recommendations(facts):
            recs.append({"target_type": "student", "target_id": facts["student_id"],
                         "rule_id": item["rule_id"], "message": item["message"]})
    return recs


def main():
    with engine.begin() as conn:
        df = load_frame(conn)
        print(f"Loaded {len(df)} students\n")

        print("Department quality:")
        dept_rows, dept_recs = build_departments(df)
        student_recs = build_students(df)

        conn.execute(text("DELETE FROM Recommendations"))
        conn.execute(text("DELETE FROM DepartmentQuality"))
        pd.DataFrame(dept_rows).to_sql(
            "DepartmentQuality",
            conn,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=100
        )
        pd.DataFrame(dept_recs + student_recs).to_sql(
            "Recommendations",
            conn,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=500
        )

    counts = pd.DataFrame(student_recs)["rule_id"].value_counts().sort_index()
    print(f"\nStudent recommendations saved: {len(student_recs)}")
    print(counts.to_string())
    print("\nKnowledge base applied and saved.")


if __name__ == "__main__":
    main()