"use strict";

Pages.students = async function (token) {
  const DEPARTMENTS = ["Business", "CS", "Engineering", "Mathematics"];
  const PAGE_SIZE = 15;
  const state = { department: "", risk_level: "", search: "", sort: "probability_desc", page: 1 };

  const html = `
    ${pageHeader("Students", "Search and filter students by predicted risk. Click a row to see the full record and the recommendations that apply.")}
    <div class="panel filters">
      <label>Department
        <select id="fDept"><option value="">All</option>${DEPARTMENTS.map(d => `<option>${d}</option>`).join("")}</select></label>
      <label>Predicted risk level
        <select id="fLevel"><option value="">All</option><option>High</option><option>Medium</option><option>Low</option></select></label>
      <label>Student ID starts with
        <input id="fSearch" placeholder="e.g. S10"></label>
      <label>Sort by
        <select id="fSort">
          <option value="probability_desc">Highest risk first</option>
          <option value="probability_asc">Lowest risk first</option>
          <option value="id">Student ID</option>
        </select></label>
      <button class="btn" id="fApply">Apply</button>
      <button class="btn ghost" id="fReset">Reset</button>
    </div>
    <div class="panel"><div id="tableWrap" class="table-wrap"></div><div class="pager" id="pager"></div></div>
    <div id="modal" class="modal hidden"></div>`;
  if (!render(token, html)) return;

  const wrap = document.getElementById("tableWrap");
  const pager = document.getElementById("pager");
  const modal = document.getElementById("modal");

  async function load() {
    wrap.innerHTML = '<p class="muted">Loading...</p>';
    const qs = new URLSearchParams({ sort: state.sort, page: state.page, page_size: PAGE_SIZE });
    if (state.department) qs.set("department", state.department);
    if (state.risk_level) qs.set("risk_level", state.risk_level);
    if (state.search) qs.set("search", state.search);
    try {
      const data = await api("/students?" + qs.toString());
      if (token !== routeToken) return;
      draw(data);
    } catch (err) {
      wrap.innerHTML = `<p class="error-text">${esc(err.message)}</p>`;
    }
  }

  function draw(data) {
    if (!data.items.length) {
      wrap.innerHTML = '<p class="muted">No students match these filters.</p>';
      pager.innerHTML = "";
      return;
    }
    const rows = data.items.map(r => `
      <tr class="clickable" data-id="${esc(r.student_id)}">
        <td><strong>${esc(r.student_id)}</strong></td>
        <td>${esc(r.department)}</td>
        <td>${num(r.attendance)}%</td>
        <td>${num(r.midterm_score)}</td>
        <td>${num(r.assignments_avg)}</td>
        <td>${esc(r.grade)}</td>
        <td><span class="bar"><span class="bar-fill ${esc(r.risk_level)}" style="width:${(r.risk_probability * 100).toFixed(0)}%"></span></span>${percent(r.risk_probability)}</td>
        <td>${levelBadge(r.risk_level)}</td>
      </tr>`).join("");
    wrap.innerHTML = `<table>
      <thead><tr><th>ID</th><th>Department</th><th>Attendance</th><th>Midterm</th><th>Assignments</th>
      <th>Final grade</th><th>Predicted risk</th><th>Level</th></tr></thead><tbody>${rows}</tbody></table>`;

    const pages = Math.max(1, Math.ceil(data.total / PAGE_SIZE));
    pager.innerHTML = `<span>${data.total.toLocaleString()} students - page ${data.page} of ${pages}</span>
      <button class="btn ghost" data-go="-1" ${data.page <= 1 ? "disabled" : ""}>Previous</button>
      <button class="btn ghost" data-go="1" ${data.page >= pages ? "disabled" : ""}>Next</button>`;
  }

  async function openStudent(id) {
    modal.classList.remove("hidden");
    modal.innerHTML = '<div class="modal-card"><p class="muted">Loading...</p></div>';
    try {
      const d = await api("/students/" + encodeURIComponent(id));
      const s = d.student;
      const item = (label, value) => `<div><small>${esc(label)}</small><strong>${value}</strong></div>`;
      const recs = d.recommendations.length
        ? d.recommendations.map(r => `<div class="rec"><small>Rule ${esc(r.rule_id)}</small>${esc(r.message)}</div>`).join("")
        : '<p class="muted">No recommendations triggered for this student.</p>';
      modal.innerHTML = `<div class="modal-card">
        <div class="modal-head"><h3>Student ${esc(s.student_id)}</h3><button class="btn ghost" id="closeModal">Close</button></div>
        <h3>Model prediction</h3>
        <div class="kv">
          ${item("Predicted risk", percent(s.risk_probability))}
          ${item("Risk level", levelBadge(s.risk_level))}
          ${item("Model", esc(s.model_name))}
          ${item("Actually at risk", s.at_risk ? "Yes (grade D or F)" : "No")}
        </div>
        <h3>Information used by the model</h3>
        <div class="kv">
          ${item("Department", esc(s.department))}
          ${item("Attendance", num(s.attendance) + "%")}
          ${item("Midterm", num(s.midterm_score))}
          ${item("Assignments avg", num(s.assignments_avg))}
          ${item("Quizzes avg", num(s.quizzes_avg))}
          ${item("Participation", num(s.participation_score))}
          ${item("Study hours / week", num(s.study_hours_per_week))}
          ${item("Stress (1-10)", esc(s.stress_level))}
          ${item("Sleep hours", num(s.sleep_hours))}
          ${item("Internet at home", esc(s.internet_access))}
        </div>
        <h3>Final outcome (not used by the model)</h3>
        <div class="kv">
          ${item("Final exam", num(s.final_score))}
          ${item("Projects", num(s.projects_score))}
          ${item("Total score", num(s.total_score))}
          ${item("Grade", esc(s.grade))}
        </div>
        <h3>Recommendations</h3>${recs}
      </div>`;
    } catch (err) {
      modal.innerHTML = `<div class="modal-card"><p class="error-text">${esc(err.message)}</p>
        <button class="btn ghost" id="closeModal">Close</button></div>`;
    }
  }

  /* ---------- events ---------- */
  function apply() {
    state.department = document.getElementById("fDept").value;
    state.risk_level = document.getElementById("fLevel").value;
    state.search = document.getElementById("fSearch").value.trim();
    state.sort = document.getElementById("fSort").value;
    state.page = 1;
    load();
  }
  document.getElementById("fApply").onclick = apply;
  document.getElementById("fSearch").onkeydown = e => { if (e.key === "Enter") apply(); };
  document.getElementById("fReset").onclick = () => {
    ["fDept", "fLevel", "fSearch"].forEach(id => (document.getElementById(id).value = ""));
    document.getElementById("fSort").value = "probability_desc";
    apply();
  };
  pager.onclick = e => {
    const b = e.target.closest("button[data-go]");
    if (b && !b.disabled) { state.page += Number(b.dataset.go); load(); }
  };
  wrap.onclick = e => {
    const row = e.target.closest("tr[data-id]");
    if (row) openStudent(row.dataset.id);
  };
  modal.onclick = e => {
    if (e.target === modal || e.target.id === "closeModal") modal.classList.add("hidden");
  };

  load();
};