"""
Phase 1 - Exploratory Data Analysis.

Produces report-ready charts in docs/figures/ and two tables:
  - docs/department_summary.csv  (used later to set quality-rule thresholds)
  - docs/eda_summary.txt         (overall averages + correlations with risk)
"""
import matplotlib
matplotlib.use("Agg")  # save charts to files without opening windows
import matplotlib.pyplot as plt

from config import (
    CLEAN_CSV, FIGURES_DIR, NUMERIC_FEATURES, REPORTS_DIR, TARGET, read_csv_safe,
)

RISK_COLORS = {0: "#2e7d32", 1: "#c62828"}
RISK_NAMES = {0: "Not At Risk", 1: "At Risk"}


def save(fig, name):
    """Save a figure into docs/figures and close it."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=150)
    plt.close(fig)
    print(f"Saved figure: {name}")


def grade_distribution(df):
    counts = df["grade"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(counts.index, counts.values, color="#1565c0")
    ax.bar_label(bars)
    ax.set(title="Grade Distribution", xlabel="Grade", ylabel="Number of students")
    save(fig, "01_grade_distribution.png")


def risk_by_department(summary):
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(summary.index, summary["at_risk_rate"], color="#c62828")
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set(title="At-Risk Students by Department", xlabel="Department",
           ylabel="At-risk rate (%)")
    save(fig, "02_at_risk_by_department.png")


def scatter_vs_total(df, column, filename, label):
    fig, ax = plt.subplots(figsize=(7, 5))
    for value in (0, 1):
        part = df[df[TARGET] == value]
        ax.scatter(part[column], part["total_score"], s=8, alpha=0.5,
                   color=RISK_COLORS[value], label=RISK_NAMES[value])
    ax.set(title=f"{label} vs Total Score", xlabel=label, ylabel="Total score")
    ax.legend()
    save(fig, filename)


def feature_boxplots(df):
    """One boxplot per model feature, split by risk class."""
    fig, axes = plt.subplots(3, 3, figsize=(12, 10))
    for ax, col in zip(axes.flat, NUMERIC_FEATURES):
        groups = [df.loc[df[TARGET] == v, col].dropna() for v in (0, 1)]
        ax.boxplot(groups)
        ax.set_xticks([1, 2], [RISK_NAMES[0], RISK_NAMES[1]])
        ax.set_title(col)
    fig.suptitle("Numeric Features by Risk Class")
    save(fig, "05_feature_boxplots.png")


def correlation_heatmap(df):
    cols = NUMERIC_FEATURES + ["final_score", "projects_score", "total_score", TARGET]
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(11, 9))
    image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)), cols, rotation=45, ha="right")
    ax.set_yticks(range(len(cols)), cols)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig.colorbar(image, ax=ax)
    ax.set_title("Correlation Heatmap")
    save(fig, "06_correlation_heatmap.png")
    return corr[TARGET].drop(TARGET).sort_values(ascending=False)


def department_summary(df):
    summary = df.groupby("department").agg(
        students=("student_id", "count"),
        at_risk_rate=(TARGET, "mean"),
        avg_attendance=("attendance", "mean"),
        avg_midterm=("midterm_score", "mean"),
        avg_participation=("participation_score", "mean"),
        avg_study_hours=("study_hours_per_week", "mean"),
        avg_stress=("stress_level", "mean"),
        avg_sleep=("sleep_hours", "mean"),
        avg_total=("total_score", "mean"),
    )
    summary["at_risk_rate"] = summary["at_risk_rate"] * 100
    return summary.round(2)


def main():
    df = read_csv_safe(CLEAN_CSV)
    print(f"Loaded clean data: {df.shape}")

    summary = department_summary(df)

    grade_distribution(df)
    risk_by_department(summary)
    scatter_vs_total(df, "attendance", "03_attendance_vs_total.png", "Attendance (%)")
    scatter_vs_total(df, "study_hours_per_week", "04_study_hours_vs_total.png",
                     "Study hours per week")
    feature_boxplots(df)
    target_corr = correlation_heatmap(df)

    summary.to_csv(REPORTS_DIR / "department_summary.csv")

    overall = df[NUMERIC_FEATURES + ["total_score"]].mean().round(2)
    lines = [
        "=== Department summary ===", summary.to_string(),
        f"\nOverall at-risk rate: {df[TARGET].mean() * 100:.1f}%",
        "\n=== Overall averages ===", overall.to_string(),
        "\n=== Correlation with at_risk (positive = more risk) ===", target_corr.round(3).to_string(),
    ]
    text = "\n".join(lines)
    print("\n" + text)
    (REPORTS_DIR / "eda_summary.txt").write_text(text, encoding="utf-8")
    print(f"\nSummary saved to {REPORTS_DIR / 'eda_summary.txt'}")


if __name__ == "__main__":
    main()