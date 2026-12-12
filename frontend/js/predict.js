"use strict";

Pages.predict = async function (token) {
  // [field name, label, min, max, step]
  const NUMERIC = [
    ["age", "Age (years)", 15, 60, 1],
    ["attendance", "Attendance (%)", 0, 100, 0.1],
    ["midterm_score", "Midterm score", 0, 100, 0.1],
    ["assignments_avg", "Assignments average", 0, 100, 0.1],
    ["quizzes_avg", "Quizzes average", 0, 100, 0.1],
    ["participation_score", "Participation score", 0, 100, 0.1],
    ["study_hours_per_week", "Study hours per week", 0, 100, 0.1],
    ["stress_level", "Stress level (1-10)", 1, 10, 1],
    ["sleep_hours", "Sleep hours per night", 0, 24, 0.1],
  ];
  // [field name, label, options]
  const SELECTS = [
    ["gender", "Gender", ["Female", "Male"]],
    ["department", "Department", ["Business", "CS", "Engineering", "Mathematics"]],
    ["extracurricular", "Extracurricular activities", ["Yes", "No"]],
    ["internet_access", "Internet access at home", ["Yes", "No"]],
    ["parent_education", "Parent education", ["None", "High School", "Bachelor's", "Master's", "PhD"]],
    ["family_income", "Family income", ["Low", "Medium", "High"]],
  ];
  const PRESETS = {
    struggling: { age: 21, attendance: 62, midterm_score: 48, assignments_avg: 55, quizzes_avg: 52,
      participation_score: 25, study_hours_per_week: 8, stress_level: 8, sleep_hours: 4.5,
      gender: "Male", department: "CS", extracurricular: "No", internet_access: "No",
      parent_education: "High School", family_income: "Low" },
    strong: { age: 21, attendance: 95, midterm_score: 90, assignments_avg: 92, quizzes_avg: 88,
      participation_score: 80, study_hours_per_week: 25, stress_level: 3, sleep_hours: 8,
      gender: "Female", department: "Engineering", extracurricular: "Yes", internet_access: "Yes",
      parent_education: "Master's", family_income: "High" },
  };

  const numericHtml = NUMERIC.map(([name, label, min, max, step]) =>
    `<label>${label}<input type="number" name="${name}" min="${min}" max="${max}" step="${step}" required></label>`).join("");
  const selectHtml = SELECTS.map(([name, label, options]) =>
    `<label>${label}<select name="${name}">${options.map(o => `<option value="${esc(o)}">${esc(o)}</option>`).join("")}</select></label>`).join("");

  const html = `
    ${pageHeader("Predict Risk",
      "Enter a student's <strong>mid-semester</strong> information. The trained model estimates the chance that the student " +
      "will finish with grade D or F, and the knowledge base suggests actions. No final-exam or project scores are needed.")}
    <div class="panel">
      <form id="predictForm">
        <div class="form-grid">${numericHtml}${selectHtml}</div>
        <div class="btn-row">
          <button class="btn" type="submit" id="goBtn">Predict risk</button>
          <button class="btn ghost" type="button" id="presetBad">Example: struggling student</button>
          <button class="btn ghost" type="button" id="presetGood">Example: strong student</button>
        </div>
      </form>
    </div>
    <div id="result"></div>`;
  if (!render(token, html)) return;

  const form = document.getElementById("predictForm");
  const result = document.getElementById("result");

  function fill(values) {
    Object.entries(values).forEach(([k, v]) => { form.elements[k].value = v; });
  }
  fill(PRESETS.struggling);
  document.getElementById("presetBad").onclick = () => fill(PRESETS.struggling);
  document.getElementById("presetGood").onclick = () => fill(PRESETS.strong);

  form.onsubmit = async e => {
    e.preventDefault();
    const payload = {};
    NUMERIC.forEach(([name]) => (payload[name] = Number(form.elements[name].value)));
    SELECTS.forEach(([name]) => (payload[name] = form.elements[name].value));

    const btn = document.getElementById("goBtn");
    btn.disabled = true;
    result.innerHTML = '<p class="muted">Predicting...</p>';
    try {
      const r = await api("/predict", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
      });
      show(r);
    } catch (err) {
      result.innerHTML = `<div class="panel"><p class="error-text">${esc(err.message)}</p></div>`;
    } finally {
      btn.disabled = false;
    }
  };

  function show(r) {
    const maxAbs = Math.max(0.001, ...r.top_factors.map(f => Math.abs(f.effect)));
    const factors = r.top_factors.map(f => `
      <div class="factor">
        <span>${esc(nice(f.feature))}</span>
        <div class="factor-track"><div class="factor-bar ${f.effect > 0 ? "up" : "down"}" style="width:${(Math.abs(f.effect) / maxAbs * 100).toFixed(0)}%"></div></div>
        <span>${f.effect > 0 ? "+" : ""}${f.effect.toFixed(2)}</span>
      </div>`).join("");
    const recs = r.recommendations.length
      ? r.recommendations.map(x => `<div class="rec"><small>Rule ${esc(x.rule_id)} - ${esc(x.name)}</small>${esc(x.message)}</div>`).join("")
      : '<p class="muted">No recommendations triggered. This student looks on track.</p>';

    result.innerHTML = `
      <div class="panel">
        <div class="result-top">
          <div><div class="big-prob ${esc(r.risk_level)}">${percent(r.risk_probability)}</div>
               <div class="muted">estimated probability of being at risk</div></div>
          <div>${levelBadge(r.risk_level)}
               <div class="muted" style="margin-top:8px">Prediction: <strong>${r.predicted_at_risk ? "At risk" : "Not at risk"}</strong><br>Model: ${esc(r.model)}</div></div>
        </div>
        ${r.top_factors.length ? `<h3>What drove this prediction</h3>
          <p class="muted">Red bars push the risk up and green bars push it down. Numeric inputs are compared with the average student.</p>${factors}` : ""}
      </div>
      <div class="panel"><h3>Recommendations from the knowledge base</h3>${recs}</div>`;
  }
};