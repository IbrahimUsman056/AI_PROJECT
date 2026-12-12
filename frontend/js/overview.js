"use strict";

Pages.overview = async function (token) {
  const s = await api("/summary");

  const levels = ["Low", "Medium", "High"];
  const levelCount = Object.fromEntries(s.predicted_risk_levels.map(r => [r.risk_level, r.students]));
  const statusRows = s.department_status.map(d =>
    `<li><span>${esc(d.department)}</span>${statusBadge(d.status)}</li>`).join("");

  const html = `
    ${pageHeader("Overview",
      "Summary of the student data and the early-warning model. <strong>Actually at risk</strong> means the student " +
      "finished with grade D or F. <strong>Predicted risk</strong> is what the model estimated from mid-semester information only.")}
    <div class="cards">
      ${card("Total students", s.total_students.toLocaleString(), "records in the dataset")}
      ${card("Actually at risk", s.at_risk_students.toLocaleString(), s.at_risk_percent + "% of students (grade D or F)", "bad")}
      ${card("Average attendance", s.avg_attendance + "%", "across all students")}
      ${card("Average total score", s.avg_total_score, "out of 100")}
    </div>
    <div class="grid-2">
      <div class="panel"><h3>Grade distribution</h3><div class="chart-box"><canvas id="gradeChart"></canvas></div></div>
      <div class="panel"><h3>Actual at-risk rate by department (%)</h3><div class="chart-box"><canvas id="deptChart"></canvas></div></div>
    </div>
    <div class="grid-2">
      <div class="panel"><h3>Predicted risk levels</h3>
        <div class="chart-box"><canvas id="levelChart"></canvas></div>
        <p class="muted">Low: probability under 40%. Medium: 40% to 60%. High: 60% or more.</p></div>
      <div class="panel"><h3>Department quality status</h3>
        <ul class="status-list">${statusRows}</ul>
        <p class="muted">Produced by the rule-based knowledge system. <a href="#departments">See details</a>.</p></div>
    </div>`;
  if (!render(token, html)) return;

  const plain = { maintainAspectRatio: false, plugins: { legend: { display: false } } };

  makeChart("gradeChart", {
    type: "bar",
    data: { labels: s.grade_distribution.map(g => g.grade),
            datasets: [{ label: "Students", data: s.grade_distribution.map(g => g.students), backgroundColor: COLORS.blue }] },
    options: { ...plain, scales: { y: { beginAtZero: true } } },
  });

  makeChart("deptChart", {
    type: "bar",
    data: { labels: s.at_risk_by_department.map(d => d.department),
            datasets: [{ label: "At-risk rate (%)", data: s.at_risk_by_department.map(d => d.at_risk_rate), backgroundColor: COLORS.red }] },
    options: { ...plain, scales: { y: { beginAtZero: true } } },
  });

  makeChart("levelChart", {
    type: "doughnut",
    data: { labels: levels, datasets: [{ data: levels.map(l => levelCount[l] || 0),
            backgroundColor: [COLORS.green, COLORS.amber, COLORS.red] }] },
    options: { maintainAspectRatio: false, plugins: { legend: { position: "bottom" } } },
  });
};