"""
Rule-based knowledge system (course: knowledge-based agents, Weeks 9-10, Lab 9).

TELL  : facts are given as a dictionary (for example average attendance).
RULES : IF-THEN rules test the facts and conclude new facts.
FORWARD CHAINING: rules are applied repeatedly until no new fact can be derived.

Two knowledge bases:
  - Department quality: alert rules, then status rules that use the alerts
    (the status is a fact derived from other derived facts).
  - Student recommendations: indicator rules, a priority rule and a fallback rule.

All thresholds are policy parameters kept in the two dictionaries below.
"""
from dataclasses import dataclass
from typing import Callable

# ----------------------------------------------------------------- thresholds
DEPT_THRESHOLDS = {
    "max_at_risk_rate": 40.0,      # % of students with grade D or F
    "min_attendance": 75.0,        # average attendance %
    "min_participation": 50.0,     # average participation score
    "max_stress": 5.5,             # average stress level (1-10)
    "min_study_hours": 17.5,       # average study hours per week
    "critical_alert_count": 3,     # this many alerts -> status Critical
}

STUDENT_THRESHOLDS = {
    "min_attendance": 75.0,
    "min_midterm": 60.0,
    "min_assignments": 60.0,
    "min_quizzes": 60.0,
    "min_participation": 30.0,
    "min_study_hours": 10.0,
    "high_stress": 8,
    "min_sleep": 5.0,
    "priority_probability": 0.70,  # predicted risk at or above this -> priority student
}

D = DEPT_THRESHOLDS
S = STUDENT_THRESHOLDS


# --------------------------------------------------------------------- engine
@dataclass(frozen=True)
class Rule:
    rule_id: str
    name: str
    description: str                              # IF ... THEN ... (shown on the website)
    condition: Callable[[dict, set], bool]        # (facts, derived facts) -> True/False
    conclusion: str                               # the fact asserted when the rule fires
    message: str = ""                             # recommendation text, if any


def forward_chain(rules, facts):
    """Apply the rules repeatedly until nothing new can be derived."""
    derived, fired = set(), []
    changed = True
    while changed:
        changed = False
        for rule in rules:
            if rule.conclusion not in derived and rule.condition(facts, derived):
                derived.add(rule.conclusion)
                fired.append(rule)
                changed = True
    return derived, fired


# ------------------------------------------------------ department knowledge base
def _alert_count(derived):
    return sum(1 for item in derived if item.startswith("alert:"))


DEPARTMENT_RULES = [
    Rule("D1", "HighAcademicRisk",
         f"IF at-risk rate > {D['max_at_risk_rate']}% THEN raise HighAcademicRisk alert",
         lambda f, d: f["at_risk_rate"] > D["max_at_risk_rate"], "alert:HighAcademicRisk",
         "A high share of students are at academic risk. Review assessment difficulty and "
         "teaching support, and start early-intervention programmes."),
    Rule("D2", "LowAttendance",
         f"IF average attendance < {D['min_attendance']}% THEN raise LowAttendance alert",
         lambda f, d: f["avg_attendance"] < D["min_attendance"], "alert:LowAttendance",
         "Average attendance is below target. Introduce attendance monitoring and early "
         "contact with frequently absent students."),
    Rule("D3", "LowParticipation",
         f"IF average participation < {D['min_participation']} THEN raise LowParticipation alert",
         lambda f, d: f["avg_participation"] < D["min_participation"], "alert:LowParticipation",
         "Class participation is low. Use more interactive teaching such as discussions, "
         "group work and in-class quizzes."),
    Rule("D4", "WellbeingConcern",
         f"IF average stress > {D['max_stress']} THEN raise WellbeingConcern alert",
         lambda f, d: f["avg_stress"] > D["max_stress"], "alert:WellbeingConcern",
         "Student stress is high. Offer counselling access, review workload and spread "
         "deadlines across courses."),
    Rule("D5", "LowStudyEngagement",
         f"IF average study hours < {D['min_study_hours']} THEN raise LowStudyEngagement alert",
         lambda f, d: f["avg_study_hours"] < D["min_study_hours"], "alert:LowStudyEngagement",
         "Self-study time is low. Provide study-skills workshops and structured weekly "
         "study guidance."),
    # Status rules use facts derived by the alert rules above (chained reasoning)
    Rule("D6", "Critical",
         f"IF {D['critical_alert_count']} or more alerts THEN status is Critical",
         lambda f, d: _alert_count(d) >= D["critical_alert_count"], "status:Critical"),
    Rule("D7", "Warning",
         f"IF 1 to {D['critical_alert_count'] - 1} alerts THEN status is Warning",
         lambda f, d: 1 <= _alert_count(d) < D["critical_alert_count"], "status:Warning"),
    Rule("D8", "Good",
         "IF no alerts THEN status is Good",
         lambda f, d: _alert_count(d) == 0, "status:Good"),
]


def evaluate_department(facts):
    """facts: at_risk_rate, avg_attendance, avg_participation, avg_stress, avg_study_hours."""
    derived, fired = forward_chain(DEPARTMENT_RULES, facts)
    alerts = [
        {"rule_id": r.rule_id, "alert": r.name, "description": r.description,
         "message": r.message}
        for r in fired if r.conclusion.startswith("alert:")
    ]
    status = next(c.split(":")[1] for c in derived if c.startswith("status:"))
    return {"status": status, "alerts": alerts, "fired_rules": [r.rule_id for r in fired]}


# --------------------------------------------------------- student knowledge base
INDICATOR_RECS = {f"rec:S{i}" for i in range(1, 9)}

STUDENT_RULES = [
    Rule("S1", "LowAttendance",
         f"IF attendance < {S['min_attendance']}% THEN recommend attendance counselling",
         lambda f, d: f["attendance"] < S["min_attendance"], "rec:S1",
         "Attendance is below the required level. Arrange attendance counselling and "
         "contact the student about absences."),
    Rule("S2", "WeakMidterm",
         f"IF midterm score < {S['min_midterm']} THEN recommend remedial sessions",
         lambda f, d: f["midterm_score"] < S["min_midterm"], "rec:S2",
         "Midterm result is weak. Offer remedial sessions on the midterm topics."),
    Rule("S3", "LowAssignments",
         f"IF assignment average < {S['min_assignments']} THEN recommend assignment support",
         lambda f, d: f["assignments_avg"] < S["min_assignments"], "rec:S3",
         "Assignment average is low. Provide assignment support and help with deadline planning."),
    Rule("S4", "LowQuizzes",
         f"IF quiz average < {S['min_quizzes']} THEN recommend quiz practice",
         lambda f, d: f["quizzes_avg"] < S["min_quizzes"], "rec:S4",
         "Quiz average is low. Give extra practice quizzes and short revision sessions."),
    Rule("S5", "LowParticipation",
         f"IF participation < {S['min_participation']} THEN encourage participation",
         lambda f, d: f["participation_score"] < S["min_participation"], "rec:S5",
         "Participation is very low. Encourage involvement through small-group activities."),
    Rule("S6", "LowStudyHours",
         f"IF study hours < {S['min_study_hours']} per week THEN recommend a study plan",
         lambda f, d: f["study_hours_per_week"] < S["min_study_hours"], "rec:S6",
         "Weekly study time is low. Help the student build a structured weekly study plan."),
    Rule("S7", "Wellbeing",
         f"IF stress >= {S['high_stress']} OR sleep < {S['min_sleep']} hours THEN recommend wellbeing referral",
         lambda f, d: f["stress_level"] >= S["high_stress"] or f["sleep_hours"] < S["min_sleep"],
         "rec:S7",
         "High stress or very little sleep. Refer the student to counselling or wellbeing support."),
    Rule("S8", "NoInternet",
         "IF no internet access at home THEN recommend campus resources",
         lambda f, d: f["internet_access"] == "No", "rec:S8",
         "No internet at home. Point the student to campus labs, library hours and offline study material."),
    Rule("S9", "PriorityStudent",
         f"IF predicted risk >= {S['priority_probability']:.0%} THEN priority advisor meeting",
         lambda f, d: f["risk_probability"] >= S["priority_probability"], "rec:S9",
         "Very high predicted risk. Schedule a priority meeting with an academic advisor."),
    Rule("S10", "GeneralCheckIn",
         "IF risk level is High AND no specific weak indicator fired THEN general academic check-in",
         lambda f, d: f["risk_level"] == "High" and not (INDICATOR_RECS & d), "rec:S10",
         "High predicted risk without one clear weak indicator. Hold a general academic "
         "check-in to find the cause."),
]


def student_recommendations(facts):
    """facts: attendance, midterm_score, assignments_avg, quizzes_avg, participation_score,
    study_hours_per_week, stress_level, sleep_hours, internet_access,
    risk_probability, risk_level."""
    _, fired = forward_chain(STUDENT_RULES, facts)
    return [{"rule_id": r.rule_id, "name": r.name, "message": r.message} for r in fired]


def rule_catalogue():
    """All rules and thresholds, for the 'How the AI works' page."""
    pack = lambda rules: [{"rule_id": r.rule_id, "name": r.name, "description": r.description}
                          for r in rules]
    return {
        "department_rules": pack(DEPARTMENT_RULES),
        "student_rules": pack(STUDENT_RULES),
        "department_thresholds": DEPT_THRESHOLDS,
        "student_thresholds": STUDENT_THRESHOLDS,
    }