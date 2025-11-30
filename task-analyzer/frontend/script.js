const $ = (sel) => document.querySelector(sel);
const resultsEl = $("#results");
const statusEl = $("#status");
const emptyEl = $("#empty");
const analyzeBtn = $("#analyzeBtn");
const suggestBtn = $("#suggestBtn");

function setStatus(text) {
  statusEl.textContent = text;
}

function showEmpty(show) {
  emptyEl.style.display = show ? "block" : "none";
}

function showLoading(loading) {
  if (loading) {
    setStatus("Analyzing...");
    analyzeBtn.disabled = true;
    suggestBtn.disabled = true;
  } else {
    setStatus("Ready");
    analyzeBtn.disabled = false;
    suggestBtn.disabled = false;
  }
}

function badgeClass(score) {
  if (score >= 80) return "high";
  if (score >= 30) return "medium";
  return "low";
}

function renderTasks(tasks) {
  resultsEl.innerHTML = "";
  if (!tasks || tasks.length === 0) {
    showEmpty(true);
    return;
  }
  showEmpty(false);
  tasks.forEach((t) => {
    const card = document.createElement("article");
    card.className = "task-card";
    const score = Number(t.score) || 0;
    const badge = `<span class="badge ${badgeClass(score)}">${score}</span>`;

    card.innerHTML = `
      <div class="task-title">
        <h3>${t.title || "Untitled"}</h3>
        ${badge}
      </div>
      <div class="meta">Due: ${t.due_date || "—"} • Importance: ${
      t.importance || 5
    } • Est: ${t.estimated_hours || 1}h</div>
      <div class="explain">${t.explanation || ""}</div>
    `;
    resultsEl.appendChild(card);
  });
}

function parseTasksInput() {
  const txt = $("#taskInput").value.trim();
  if (!txt) return [];
  try {
    const parsed = JSON.parse(txt);
    if (!Array.isArray(parsed)) throw new Error("Expected an array of tasks");
    return parsed;
  } catch (e) {
    throw new Error("Invalid JSON: " + (e.message || ""));
  }
}

async function callAnalyze(tasks, strategy) {
  showLoading(true);
  try {
    const resp = await fetch(
      "/api/tasks/analyze/?strategy=" + encodeURIComponent(strategy),
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(tasks),
      }
    );
    if (!resp.ok) throw new Error("Server returned " + resp.status);
    const data = await resp.json();
    return data.tasks;
  } finally {
    showLoading(false);
  }
}

analyzeBtn.addEventListener("click", async () => {
  let tasks;
  try {
    tasks = parseTasksInput();
  } catch (e) {
    setStatus(e.message);
    return;
  }
  const strategy = $("#strategy").value;
  try {
    const scored = await callAnalyze(tasks, strategy);
    renderTasks(scored);
  } catch (e) {
    console.error(e);
    setStatus("Error: " + (e.message || ""));
  }
});

suggestBtn.addEventListener("click", async () => {
  let tasks;
  try {
    tasks = parseTasksInput();
  } catch (e) {
    setStatus(e.message);
    return;
  }
  showLoading(true);
  try {
    const resp = await fetch(
      "/api/tasks/suggest/?tasks=" + encodeURIComponent(JSON.stringify(tasks))
    );
    if (!resp.ok) throw new Error("Server " + resp.status);
    const data = await resp.json();
    const items = data.suggestions.map((s) => ({
      title: s.title,
      score: s.score,
      explanation: s.why,
    }));
    renderTasks(items);
  } catch (e) {
    console.error(e);
    setStatus("Error: " + (e.message || ""));
  } finally {
    showLoading(false);
  }
});

// initial UI state
showEmpty(true);
setStatus("Ready");
