"use strict";

Pages.departments = async function (token) {
  const [depts, rules] = await Promise.all([api("/departments/quality"), api("/rules")]);
  const T = rules.department_thresholds;

  // key, label, unit, threshold key, "max" = must stay at or below, "min" = must stay at or above
  const METRICS = [
    ["at_risk_rate", "At-risk rate", "%", "max_at_risk_rate", "max"],
    ["avg_attendance", "Average attendance", "%", "min_attendance", "min"],
    ["avg_participation", "Average participation", "", "min_participation", "min"],
    ["avg_stress", "Average stress (1-10)", "", "max_stress", "max"],
    ["avg_study_hours", "Average study hours / week", "", "min_study_hours", "min"],
  ];

  const cards = depts.map(d => {
    const rows = METRICS.map(([key, label, unit, limitKey, type]) => {
      const value = Number(d[key]);
      const limit = T[limitKey];
      const bad = type === "max" ? value > limit : value < limit;
      return `<tr><td>${label}</td><td><strong>${value.toFixed(2)}${unit}</strong></td>
        <td class="muted">${type === "max" ? "at most" : "at least"} ${limit}${unit}</td>
        <td>${bad ? badge("Alert", "bad") : badge("OK", "good")}</td></tr>`;
    }).join("");
    const alerts = d.alerts.length
      ? d.alerts.map(a => `<div class="alert-item"><strong>${esc(a.alert)} (rule ${esc(a.rule_id)})</strong>
          <em>${esc(a.description)}</em>${esc(a.message)}</div>`).join("")
      : '<p class="muted">No alerts. This department meets all targets.</p>';
    return `<div class="panel">
      <div class="dept-head"><h3>${esc(d.department)} <span class="muted">(${d.students} students)</span></h3>${statusBadge(d.status)}</div>
      <table><thead><tr><th>Indicator</th><th>Value</th><th>Target</th><th></th></tr></thead><tbody>${rows}</tbody></table>
      <h3 style="margin-top:16px">Alerts and recommendations</h3>${alerts}</div>`;
  }).join("");

  const html = `
    ${pageHeader("Department Quality",
      "Each department's indicators are checked by the rule-based knowledge system. Alert rules fire first, " +
      "then status rules use the alerts to decide <em>Good</em>, <em>Warning</em> or <em>Critical</em> (forward chaining). " +
      "The targets are policy values, and the differences between departments in this dataset are small.")}
    <div class="grid-2">
      <div class="panel"><h3>At-risk rate vs target (%)</h3><div class="chart-box"><canvas id="riskChart"></canvas></div></div>
      <div class="panel"><h3>Number of alerts</h3><div class="chart-box"><canvas id="alertChart"></canvas></div></div>
    </div>
    <div class="dept-grid">${cards}</div>`;
  if (!render(token, html)) return;

  const labels = depts.map(d => d.department);
  makeChart("riskChart", {
    data: {
      labels,
      datasets: [
        { type: "bar", label: "At-risk rate", data: depts.map(d => Number(d.at_risk_rate)), backgroundColor: COLORS.red },
        { type: "line", label: "Target maximum", data: depts.map(() => T.max_at_risk_rate),
          borderColor: COLORS.grey, borderDash: [6, 6], pointRadius: 0, borderWidth: 2 },
      ],
    },
    options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true } } },
  });
  makeChart("alertChart", {
    type: "bar",
    data: { labels, datasets: [{ label: "Alerts", data: depts.map(d => d.alerts.length),
      backgroundColor: depts.map(d => ({ Good: COLORS.green, Warning: COLORS.amber, Critical: COLORS.red }[d.status])) }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } } },
  });
};