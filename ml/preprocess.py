"""
Phase 1 - Data preprocessing.

Steps:
  1. Load the raw Kaggle CSV safely.
  2. Rename columns to snake_case.
  3. Remove personal data (names, emails).
  4. Trim text, remove duplicate students and rows without a grade.
  5. Create the target label: at_risk = 1 if grade is D or F.
  6. Print and save a data-quality report.
  7. Save data/students_clean.csv.

Missing values are NOT filled here. They are filled inside the ML
pipeline in Phase 2, using training data only, to avoid leakage.
"""
from config import (
    AT_RISK_GRADES, CATEGORICAL_FEATURES, CLEAN_CSV, COLUMN_RENAME,
    ORDINAL_FEATURES, PII_COLUMNS, RANGE_CHECKS, RAW_CSV, REPORTS_DIR,
    TARGET, read_csv_safe,
)

log_lines = []


def log(message=""):
    """Print a line and keep it for the saved report."""
    print(message)
    log_lines.append(str(message))


def clean(df):
    """Apply all cleaning steps and return the clean DataFrame."""
    missing_cols = set(COLUMN_RENAME) - set(df.columns)
    if missing_cols:
        raise ValueError(f"CSV is missing expected columns: {sorted(missing_cols)}")

    df = df.rename(columns=COLUMN_RENAME)
    df = df.drop(columns=PII_COLUMNS)

    # Remove accidental spaces in text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    before = len(df)
    df = df.drop_duplicates(subset="student_id", keep="first")
    log(f"Duplicate student IDs removed: {before - len(df)}")

    before = len(df)
    df = df.dropna(subset=["grade"])
    log(f"Rows removed because grade was missing: {before - len(df)}")

    # Target label
    df["grade"] = df["grade"].str.upper()
    df[TARGET] = df["grade"].isin(AT_RISK_GRADES).astype(int)

    return df.reset_index(drop=True)


def quality_report(df):
    """Log shape, missing values, category values, range problems and class balance."""
    log("\n=== Shape ===")
    log(f"{df.shape[0]} rows, {df.shape[1]} columns")

    log("\n=== Missing values per column ===")
    missing = df.isna().sum()
    log(missing[missing > 0].to_string() if missing.any() else "No missing values")

    log("\n=== Category values (must match config.py) ===")
    for col in CATEGORICAL_FEATURES + list(ORDINAL_FEATURES) + ["grade"]:
        log(f"{col}: {sorted(df[col].dropna().unique().tolist())}")

    log("\n=== Out-of-range values ===")
    for col, (low, high) in RANGE_CHECKS.items():
        bad = ((df[col] < low) | (df[col] > high)).sum()
        log(f"{col}: {bad} values outside {low}-{high}")

    log("\n=== Target balance ===")
    for label, count in df[TARGET].value_counts().sort_index().items():
        name = "At Risk" if label == 1 else "Not At Risk"
        log(f"{name} ({label}): {count} ({count / len(df):.1%})")


def main():
    raw = read_csv_safe(RAW_CSV)
    log(f"Loaded raw data: {raw.shape[0]} rows, {raw.shape[1]} columns")

    df = clean(raw)
    quality_report(df)

    df.to_csv(CLEAN_CSV, index=False)
    log(f"\nClean data saved to {CLEAN_CSV}")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "data_quality_report.txt"
    report_path.write_text("\n".join(log_lines), encoding="utf-8")
    print(f"Report saved to {report_path}")


if __name__ == "__main__":
    main()