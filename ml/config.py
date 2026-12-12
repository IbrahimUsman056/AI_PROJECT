"""
Shared settings for every ML script: file paths, column names,
feature lists and the target definition. Change things here only.
"""
from pathlib import Path

import pandas as pd

# ---------- Paths ----------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_CSV = DATA_DIR / "students.csv"
CLEAN_CSV = DATA_DIR / "students_clean.csv"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "docs"
FIGURES_DIR = REPORTS_DIR / "figures"

# ---------- Column renaming (original -> clean snake_case) ----------
COLUMN_RENAME = {
    "Student_ID": "student_id",
    "First_Name": "first_name",
    "Last_Name": "last_name",
    "Email": "email",
    "Gender": "gender",
    "Age": "age",
    "Department": "department",
    "Attendance (%)": "attendance",
    "Midterm_Score": "midterm_score",
    "Final_Score": "final_score",
    "Assignments_Avg": "assignments_avg",
    "Quizzes_Avg": "quizzes_avg",
    "Participation_Score": "participation_score",
    "Projects_Score": "projects_score",
    "Total_Score": "total_score",
    "Grade": "grade",
    "Study_Hours_per_Week": "study_hours_per_week",
    "Extracurricular_Activities": "extracurricular",
    "Internet_Access_at_Home": "internet_access",
    "Parent_Education_Level": "parent_education",
    "Family_Income_Level": "family_income",
    "Stress_Level (1-10)": "stress_level",
    "Sleep_Hours_per_Night": "sleep_hours",
}

# Personal data: removed before anything is stored or shown
PII_COLUMNS = ["first_name", "last_name", "email"]

# ---------- Target ----------
TARGET = "at_risk"
AT_RISK_GRADES = {"D", "F"}   # grade D or F -> at risk (1)

# ---------- Features (only data available mid-semester) ----------
NUMERIC_FEATURES = [
    "age", "attendance", "midterm_score", "assignments_avg", "quizzes_avg",
    "participation_score", "study_hours_per_week", "stress_level", "sleep_hours",
]
CATEGORICAL_FEATURES = ["gender", "department", "extracurricular", "internet_access"]
# Ordered categories (lowest -> highest). Verify against the quality report.
ORDINAL_FEATURES = {
    "parent_education": ["None", "High School", "Bachelor's", "Master's", "PhD"],
    "family_income": ["Low", "Medium", "High"],
}

# Excluded from model inputs: the label is computed from these (data leakage)
LEAKAGE_COLUMNS = ["final_score", "projects_score", "total_score", "grade"]

# ---------- Valid ranges used for data-quality checks ----------
RANGE_CHECKS = {
    "age": (15, 60),
    "attendance": (0, 100),
    "midterm_score": (0, 100),
    "final_score": (0, 100),
    "assignments_avg": (0, 100),
    "quizzes_avg": (0, 100),
    "participation_score": (0, 100),
    "projects_score": (0, 100),
    "total_score": (0, 100),
    "study_hours_per_week": (0, 100),
    "stress_level": (1, 10),
    "sleep_hours": (0, 24),
}

RANDOM_STATE = 42

# Markers that really mean "missing". "None" is NOT here on purpose.
NA_MARKERS = ["", "NA", "N/A", "NaN", "nan", "null", "NULL"]


def read_csv_safe(path):
    """Read a CSV without pandas turning the category 'None' into a missing value."""
    return pd.read_csv(path, keep_default_na=False, na_values=NA_MARKERS)

# ---------- Risk levels (used by the database loader and the API) ----------
RISK_BANDS = [(0.40, "Low"), (0.60, "Medium")]   # <0.40 Low, <0.60 Medium, else High


def risk_level(probability):
    """Convert a risk probability (0-1) into Low / Medium / High."""
    for upper, name in RISK_BANDS:
        if probability < upper:
            return name
    return "High"