"""
FastAPI backend.

Run from the project root:
    py -m uvicorn backend.main:app --reload
Then open http://127.0.0.1:8000/docs
"""
import json
from contextlib import asynccontextmanager

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from backend.db import ROOT, engine
from backend.rules import rule_catalogue, student_recommendations
from backend.schemas import StudentInput
from ml.config import (
    CATEGORICAL_FEATURES, MODELS_DIR, NUMERIC_FEATURES, ORDINAL_FEATURES,
)
from ml.config import risk_level as to_risk_level
import time
from sqlalchemy.exc import InterfaceError, OperationalError

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES + list(ORDINAL_FEATURES)
state = {}   # holds the loaded model and metrics


@asynccontextmanager
async def lifespan(app):
    state["model"] = joblib.load(MODELS_DIR / "best_model.joblib")
    state["metrics"] = json.loads((MODELS_DIR / "metrics.json").read_text(encoding="utf-8"))
    yield
    state.clear()


app = FastAPI(title="AI-Based Educational Quality Control System", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])


# ------------------------------------------------------------------- helpers
def fetch(sql, **params):
    """Run a SELECT and return a list of dictionaries.
    Retries briefly if the cloud database connection was dropped."""
    for attempt in range(3):
        try:
            with engine.connect() as conn:
                return [dict(row._mapping) for row in conn.execute(text(sql), params)]
        except (OperationalError, InterfaceError):
            if attempt == 2:
                raise HTTPException(503, "Database connection failed. Please try again in a moment.")
            time.sleep(3)


def explain(df):
    """Largest contributions of each input to the predicted risk (Logistic Regression)."""
    model = state["model"]
    estimator = model.named_steps["model"]
    if not hasattr(estimator, "coef_"):
        return []
    values = model.named_steps["prep"].transform(df)[0]
    names = model.named_steps["prep"].get_feature_names_out()
    contributions = estimator.coef_[0] * values
    top = sorted(zip(names, contributions), key=lambda t: abs(t[1]), reverse=True)[:6]
    return [{"feature": str(name), "effect": round(float(c), 3),
             "direction": "increases risk" if c > 0 else "reduces risk"}
            for name, c in top]


# ----------------------------------------------------------------- endpoints
@app.get("/api/ping")
def ping():
    return {"status": "awake"}

@app.get("/api/health")
def health():
    fetch("SELECT 1 AS ok")
    return {"status": "ok", "model": state["metrics"]["best_model"]}


@app.get("/api/summary")
def summary():
    totals = fetch("""
        SELECT COUNT(*) AS total_students,
               SUM(CAST(at_risk AS SIGNED)) AS at_risk_students,
               AVG(attendance) AS avg_attendance,
               AVG(midterm_score) AS avg_midterm,
               AVG(total_score) AS avg_total_score
        FROM Students""")[0]
    total, at_risk = totals["total_students"], totals["at_risk_students"]
    return {
        "total_students": total,
        "at_risk_students": at_risk,
        "at_risk_percent": round(at_risk * 100 / total, 1),
        "avg_attendance": round(float(totals["avg_attendance"]), 1),
        "avg_midterm": round(float(totals["avg_midterm"]), 1),
        "avg_total_score": round(float(totals["avg_total_score"]), 1),
        "grade_distribution": fetch(
            "SELECT grade, COUNT(*) AS students FROM Students GROUP BY grade ORDER BY grade"),
        "predicted_risk_levels": fetch(
            "SELECT risk_level, COUNT(*) AS students FROM Predictions GROUP BY risk_level"),
        "at_risk_by_department": fetch("""
            SELECT department, COUNT(*) AS students,
                   ROUND(AVG(CAST(at_risk AS DECIMAL(10,4))) * 100, 1) AS at_risk_rate
            FROM Students GROUP BY department ORDER BY department"""),
        "department_status": fetch(
            "SELECT department, status FROM DepartmentQuality ORDER BY department"),
    }


SORTS = {
    "probability_desc": "p.risk_probability DESC, s.student_id",
    "probability_asc": "p.risk_probability ASC, s.student_id",
    "id": "s.student_id",
}


@app.get("/api/students")
def list_students(
    department: str | None = None,
    risk_level: str | None = None,
    search: str | None = None,
    sort: str = "probability_desc",
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    if sort not in SORTS:
        raise HTTPException(400, f"sort must be one of {list(SORTS)}")
    where, params = [], {}
    if department:
        where.append("s.department = :department")
        params["department"] = department
    if risk_level:
        where.append("p.risk_level = :risk_level")
        params["risk_level"] = risk_level
    if search:
        where.append("s.student_id LIKE :search")
        params["search"] = search.strip() + "%"
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    base = ("FROM Students s JOIN Predictions p ON p.student_id = s.student_id " + clause)

    total = fetch("SELECT COUNT(*) AS n " + base, **params)[0]["n"]
    items = fetch(
        f"""SELECT s.student_id, s.department, s.attendance, s.midterm_score,
                   s.assignments_avg, s.grade, s.at_risk,
                   p.risk_probability, p.risk_level
            {base}
            ORDER BY {SORTS[sort]}
            LIMIT :limit OFFSET :offset""",
        offset=(page - 1) * page_size, limit=page_size, **params)
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@app.get("/api/students/{student_id}")
def student_detail(student_id: str):
    rows = fetch("""
        SELECT s.*, p.risk_probability, p.risk_level, p.model_name
        FROM Students s JOIN Predictions p ON p.student_id = s.student_id
        WHERE s.student_id = :id""", id=student_id)
    if not rows:
        raise HTTPException(404, "Student not found")
    recs = fetch("""
        SELECT rule_id, message FROM Recommendations
        WHERE target_type = 'student' AND target_id = :id
        ORDER BY recommendation_id""", id=student_id)
    return {"student": rows[0], "recommendations": recs}


@app.post("/api/predict")
def predict(student: StudentInput):
    data = student.model_dump()
    df = pd.DataFrame([data])[FEATURES]
    probability = float(state["model"].predict_proba(df)[0, 1])
    level = to_risk_level(probability)
    facts = {**data, "risk_probability": probability, "risk_level": level}
    return {
        "risk_probability": round(probability, 4),
        "risk_level": level,
        "predicted_at_risk": probability >= 0.5,
        "model": state["metrics"]["best_model"],
        "top_factors": explain(df),
        "recommendations": student_recommendations(facts),
    }


@app.get("/api/departments/quality")
def department_quality():
    departments = fetch("SELECT * FROM DepartmentQuality ORDER BY department")
    for dept in departments:
        dept["alerts"] = json.loads(dept.pop("alerts_json") or "[]")
    return departments


@app.get("/api/rules")
def rules():
    return rule_catalogue()


@app.get("/api/model/metrics")
def model_metrics():
    return state["metrics"]


# Serve the website (Phase 5). Must stay LAST so it does not hide the API routes.
FRONTEND_DIR = ROOT / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")