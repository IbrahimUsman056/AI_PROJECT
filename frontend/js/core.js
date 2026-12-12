"use strict";
/* Shared helpers: API calls, small HTML builders, charts and the page router. */

// Local run, or the page is served by Render itself: same address.
// Page hosted on Vercel: call the Render API directly.
const CFG = window.APP_CONFIG || {};
const IS_LOCAL = ["localhost", "127.0.0.1"].includes(location.hostname);
const REMOTE_API = (CFG.apiBase || "").replace(/\/$/, "");
const API_BASE = (!IS_LOCAL && REMOTE_API && location.origin !== REMOTE_API) ? REMOTE_API : "";
const API = API_BASE + "/api";
fetch(API + "/ping").catch(() => {});   // wakes a sleeping free server as soon as the site opens

const Pages = {};            // every page file registers itself here
const COLORS = { blue: "#2563eb", red: "#dc2626", green: "#16a34a", amber: "#d97706", grey: "#94a3b8" };
let activeCharts = [];
let routeToken = 0;          // changes on every navigation so slow responses can be ignored

if (window.Chart) {
  Chart.defaults.font.family = '"Segoe UI", system-ui, sans-serif';
  Chart.defaults.color = "#475569";
}

/* ---------- formatting ---------- */
function esc(value) {                       // protects the page from unsafe text
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[ch]));
}
const num = (n, d = 1) => Number(n).toFixed(d);
const percent = (p, d = 1) => (Number(p) * 100).toFixed(d) + "%";
const nice = text => String(text).replace(/_/g, " ");

/* ---------- API ---------- */
async function api(path, options) {
  const res = await fetch(API + path, options);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
      else if (Array.isArray(body.detail)) {
        detail = body.detail.map(e => `${e.loc[e.loc.length - 1]}: ${e.msg}`).join("; ");
      }
    } catch (_) { /* keep default text */ }
    throw new Error(`${res.status} - ${detail}`);
  }
  return res.json();
}

/* ---------- HTML builders ---------- */
const pageHeader = (title, sub) => `<h1>${esc(title)}</h1><p class="sub">${sub}</p>`;
const card = (label, value, note, kind = "") =>
  `<div class="card ${kind}"><div class="label">${esc(label)}</div>
   <div class="value">${esc(value)}</div><div class="note">${esc(note)}</div></div>`;
const badge = (text, kind) => `<span class="badge ${kind}">${esc(text)}</span>`;
const levelBadge = level => badge(level, { Low: "good", Medium: "warn", High: "bad" }[level] || "");
const statusBadge = status => badge(status, { Good: "good", Warning: "warn", Critical: "bad" }[status] || "");

/* ---------- rendering and charts ---------- */
const appEl = () => document.getElementById("app");

function render(token, html) {              // returns false if the user already left this page
  if (token !== routeToken) return false;
  appEl().innerHTML = html;
  return true;
}
function makeChart(canvasId, config) {
  const chart = new Chart(document.getElementById(canvasId), config);
  activeCharts.push(chart);
  return chart;
}
function destroyCharts() {
  activeCharts.forEach(c => c.destroy());
  activeCharts = [];
}
function showError(err) {
  appEl().innerHTML = `<div class="error-box"><h3>Something went wrong</h3>
    <p class="error-text">${esc(err.message)}</p>
    <p class="muted">If the server was asleep, wait a few seconds and try again.</p>
    <button class="btn" onclick="route()">Try again</button></div>`;
}

/* ---------- router ---------- */
async function route() {
  const name = location.hash.slice(1) || "home";
  const page = Pages[name] ? name : "home";
  document.querySelectorAll("#nav a").forEach(a =>
    a.classList.toggle("active", a.dataset.page === page));
  destroyCharts();
  const token = ++routeToken;
  appEl().innerHTML = `<div class="loading"><div class="spinner"></div>
    <p>Loading... the server may need a moment to wake up.</p></div>`;
  window.scrollTo(0, 0);
  try {
    await Pages[page](token);
  } catch (err) {
    if (token === routeToken) showError(err);
  }
}
window.addEventListener("hashchange", route);
window.addEventListener("load", route);

// Escape closes any open pop-up
document.addEventListener("keydown", e => {
  if (e.key === "Escape") {
    document.querySelectorAll(".modal:not(.hidden)").forEach(m => m.classList.add("hidden"));
  }
});