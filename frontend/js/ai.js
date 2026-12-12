"use strict";

Pages.ai = async function (token) {
  const [m, rules] = await Promise.all([api("/model/metrics"), api("/rules")]);
  const best = m.best_model;
  const f3 = x => Number(x).toFixed(3);

  /* ---------- model comparison table ---------- */
  const rows = Object.entries(m.models).map(([name, r]) => `
    <tr class="${name === best ? "selected-row" : ""}">
      <td>${esc(name)} ${name === best ? badge("Selected", "good") : ""}</td>
      <td>${f3(r.cv.accuracy.mean)}</td><td>${f3(r.cv.precision.mean)}</td>
      <td>${f3(r.cv.recall.mean)}</td><td>${f3(r.cv.f1.mean)} <span class="muted">&plusmn;${f3(r.cv.f1.std)}</span></td>
      <td>${f3(r.cv.roc_auc.mean)}</td>
      <td>${f3(r.test.accuracy)}</td><td>${f3(r.test.recall)}</td><td>${f3(r.test.f1)}</td>
    </tr>`).join("");

  /* ---------- confusion matrix (rows = actual, columns = predicted) ---------- */
  const [[tn, fp], [fn, tp]] = m.models[best].confusion_matrix;
  const matrix = `<table class="cm"><thead><tr><th></th><th>Predicted: Not at risk</th><th>Predicted: At risk</th></tr></thead>
    <tbody><tr><th>Actual: Not at risk</th><td class="hit">${tn}</td><td class="miss">${fp}</td></tr>
    <tr><th>Actual: At risk</th><td class="miss">${fn}</td><td class="hit">${tp}</td></tr></tbody></table>`;

  /* ---------- ablation ---------- */
  const early = m.ablation.early_warning_random_forest.accuracy.mean;
  const late = m.ablation.with_late_features_random_forest.accuracy.mean;

  /* ---------- rules ---------- */
  const ruleTable = list => `<table><thead><tr><th>Rule</th><th>Name</th><th>Meaning</th></tr></thead><tbody>
    ${list.map(r => `<tr><td><strong>${esc(r.rule_id)}</strong></td><td>${esc(r.name)}</td><td>${esc(r.description)}</td></tr>`).join("")}
    </tbody></table>`;

  const coefs = (m.logistic_coefficients || []).slice(0, 10);

  const html = `
    ${pageHeader("How the AI Works",
      "Four classifiers were trained on mid-semester information, compared with 10-fold cross-validation, and the best one by " +
      "F1-score for the at-risk class was selected. A rule-based knowledge system then turns predictions and department " +
      "statistics into alerts and recommendations.")}

    <div class="panel">
      <h3>Model comparison</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>Model</th><th>CV accuracy</th><th>CV precision</th><th>CV recall</th><th>CV F1</th><th>CV ROC-AUC</th>
        <th>Test accuracy</th><th>Test recall</th><th>Test F1</th></tr></thead><tbody>${rows}</tbody></table></div>
      <p class="muted">CV = 10-fold stratified cross-validation on the 4,000 training students. Test = 1,000 held-out students.
      The selected model was chosen by the highest CV F1, because missing a struggling student is worse than a false alarm.</p>
    </div>

    <div class="grid-2">
      <div class="panel"><h3>Model comparison chart</h3><div class="chart-box"><canvas id="cmpChart"></canvas></div></div>
      <div class="panel"><h3>Confusion matrix - ${esc(best)} (test set)</h3>${matrix}
        <p class="muted">Green cells are correct predictions, red cells are mistakes. The model is tuned to catch at-risk students,
        so it raises some false alarms (top right).</p></div>
    </div>

    <div class="grid-2">
      <div class="panel"><h3>Random Forest - feature importance</h3><div class="chart-box"><canvas id="impChart"></canvas></div></div>
      <div class="panel"><h3>${esc(best)} - strongest coefficients</h3>
        ${coefs.length ? '<div class="chart-box"><canvas id="coefChart"></canvas></div>'
                       : '<p class="muted">Coefficients are not available in the saved metrics file.</p>'}</div>
    </div>

    <div class="panel">
      <h3>Why late-semester scores are excluded (data leakage)</h3>
      <div class="kpis">
        <div><div class="kpi-value">${(early * 100).toFixed(1)}%</div><div class="kpi-label">Accuracy using mid-semester information only (early warning)</div></div>
        <div><div class="kpi-value" style="color:${COLORS.red}">${(late * 100).toFixed(1)}%</div><div class="kpi-label">Accuracy if final-exam and project scores were also used</div></div>
      </div>
      <p class="sub">The grade is calculated from the final exam and project scores, so adding them lets the model nearly copy the answer.
      That would look impressive but would be useless for early warning, because those scores do not exist yet when help is still possible.
      The honest, usable accuracy is the lower number. Both numbers come from the same Random Forest, cross-validated.</p>
    </div>

    <div class="panel">
      <h3>Reading these results</h3>
      <ul class="note-list">
        <li>Mid-semester indicators are only moderately related to the final outcome in this dataset, so accuracy is around two-thirds.</li>
        <li>The four models perform within a narrow range. The selected model is the simplest and most explainable of them.</li>
        <li>Predictions support academic advisors. They do not replace human judgement.</li>
      </ul>
    </div>

    <div class="panel"><h3>Department quality rules (knowledge base)</h3>
      <div class="table-wrap">${ruleTable(rules.department_rules)}</div></div>
    <div class="panel"><h3>Student recommendation rules (knowledge base)</h3>
      <div class="table-wrap">${ruleTable(rules.student_rules)}</div></div>`;
  if (!render(token, html)) return;

  /* ---------- charts ---------- */
  const names = Object.keys(m.models);
  const series = (label, key, color) => ({
    label, data: names.map(n => m.models[n].cv[key].mean), backgroundColor: color });
  makeChart("cmpChart", {
    type: "bar",
    data: { labels: names, datasets: [
      series("Accuracy", "accuracy", COLORS.blue),
      series("Recall", "recall", COLORS.amber),
      series("F1", "f1", COLORS.green) ] },
    options: { maintainAspectRatio: false, scales: { y: { min: 0, max: 1 } }, plugins: { legend: { position: "bottom" } } },
  });

  const imp = m.feature_importance.random_forest;
  makeChart("impChart", {
    type: "bar",
    data: { labels: imp.map(i => nice(i.feature)), datasets: [{ label: "Importance", data: imp.map(i => i.importance), backgroundColor: COLORS.blue }] },
    options: { indexAxis: "y", maintainAspectRatio: false, plugins: { legend: { display: false } } },
  });

  if (coefs.length) {
    makeChart("coefChart", {
      type: "bar",
      data: { labels: coefs.map(c => nice(c.feature)),
              datasets: [{ label: "Coefficient", data: coefs.map(c => c.coefficient),
                           backgroundColor: coefs.map(c => (c.coefficient > 0 ? COLORS.red : COLORS.green)) }] },
      options: { indexAxis: "y", maintainAspectRatio: false, plugins: { legend: { display: false } } },
    });
  }
};