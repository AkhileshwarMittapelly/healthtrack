const $ = (id) => document.getElementById(id);
const pid = () => $("pid").value.trim();

function show(text, cls) { const m = $("msg"); m.textContent = text; m.className = cls || ""; }

async function api(url, opts) {
  let res;
  try { res = await fetch(url, opts); }
  catch { throw new Error("Network error: could not reach the server. Please try again."); }
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    let detail = body && body.detail;
    if (Array.isArray(detail)) detail = detail.map((d) => d.msg.replace(/^Value error, /, "")).join("; ");
    throw new Error(detail || `Server error (${res.status}). Please try again.`);
  }
  return body;
}

function renderTable(logs) {
  const tbody = $("rows");
  tbody.replaceChildren();
  $("none").hidden = logs.length > 0;
  for (const l of logs) { // ascending order: latest at the bottom
    const tr = document.createElement("tr");
    for (const v of [new Date(l.timestamp).toLocaleString(), l.description, l.severity]) {
      const td = document.createElement("td");
      td.textContent = v; // textContent: no HTML injection
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  }
}

function renderChart(points) {
  const box = $("chart");
  if (!points.length) { box.innerHTML = '<p class="empty">No data yet.</p>'; return; }
  const W = 640, H = 220, P = 36;
  const x = (i) => P + (points.length === 1 ? (W - 2 * P) / 2 : (i * (W - 2 * P)) / (points.length - 1));
  const y = (v) => H - P - ((v - 1) / 9) * (H - 2 * P);
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const add = (tag, attrs, text) => {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (text) e.textContent = text;
    svg.appendChild(e); return e;
  };
  for (const v of [1, 5, 10]) {
    add("line", { x1: P, x2: W - P, y1: y(v), y2: y(v), stroke: "currentColor", opacity: 0.15 });
    add("text", { x: 6, y: y(v) + 4, fill: "currentColor", "font-size": 11 }, v);
  }
  add("polyline", { points: points.map((p, i) => `${x(i)},${y(p.avg_severity)}`).join(" "), fill: "none", stroke: "#2563eb", "stroke-width": 2.5 });
  points.forEach((p, i) => {
    const c = add("circle", { cx: x(i), cy: y(p.avg_severity), r: 4, fill: "#2563eb" });
    const t = document.createElementNS(NS, "title"); t.textContent = `${p.day}: avg ${p.avg_severity} (${p.count} logs)`; c.appendChild(t);
  });
  add("text", { x: P, y: H - 8, fill: "currentColor", "font-size": 11 }, points[0].day);
  add("text", { x: W - P, y: H - 8, fill: "currentColor", "font-size": 11, "text-anchor": "end" }, points[points.length - 1].day);
  box.replaceChildren(svg);
}

async function refresh() {
  const id = encodeURIComponent(pid());
  if (!pid()) { renderTable([]); renderChart([]); return; }
  try {
    const [logs, trend] = await Promise.all([api(`/api/patients/${id}/symptoms`), api(`/api/patients/${id}/trend`)]);
    renderTable(logs); renderChart(trend);
  } catch (e) { show(e.message, "err"); }
}

$("form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const description = $("desc").value.trim();
  const severity = Number($("sev").value);
  if (!pid()) return show("Please enter a patient ID.", "err");
  if (!description) return show("Please describe the symptom.", "err");
  if (!Number.isInteger(severity) || severity < 1 || severity > 10) return show("Severity must be a whole number from 1 to 10.", "err");
  $("btn").disabled = true;
  try {
    const out = await api("/api/symptoms", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ patient_id: pid(), description, severity }),
    });
    show(out.message, "ok"); $("desc").value = "";
    await refresh();
  } catch (e) { show(e.message, "err"); }
  finally { $("btn").disabled = false; }
});

$("pid").addEventListener("change", () => { show(""); refresh(); });
refresh();
