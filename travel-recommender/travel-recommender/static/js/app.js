/* app.js — Travel Destination Recommender (Frontend) */

const VIBES = [
  { label: "Adventure",         cat: "adventure", icon: "⛺" },
  { label: "Beach & Sun",       cat: "beach",     icon: "🏖️" },
  { label: "Nature & Wildlife", cat: "nature",    icon: "🌿" },
  { label: "Culture & History", cat: "culture",   icon: "🏛️" },
  { label: "Food & Cuisine",    cat: "food",      icon: "🍜" },
  { label: "City Life",         cat: "city",      icon: "🏙️" },
  { label: "Spiritual",         cat: "spiritual", icon: "🕌" },
  { label: "Photography",       cat: "photo",     icon: "📷" },
  { label: "Luxury",            cat: "luxury",    icon: "💎" },
  { label: "Backpacking",       cat: "budget",    icon: "🎒" },
  { label: "Road Trip",         cat: "road",      icon: "🚗" },
  { label: "Winter & Snow",     cat: "snow",      icon: "❄️" },
];

const DURATIONS = [
  "Weekend (2–3 days)",
  "Short (4–6 days)",
  "Week (7 days)",
  "Long (10–14 days)",
  "Extended (15+ days)",
];

const BUDGET_LABELS = [
  "", "Low (under $500)", "Economy ($500–1000)",
  "Medium ($1000–2000)", "Comfortable ($2000–3500)", "Luxury ($3500+)",
];

let selectedVibes   = new Set();
let selectedDuration = null;

/* ─── Build UI ─── */

function buildVibeGrid() {
  const grid = document.getElementById("vibeGrid");
  VIBES.forEach(v => {
    const btn = document.createElement("button");
    btn.className = "vibe-btn";
    btn.innerHTML = `${v.icon} ${v.label}`;
    btn.dataset.label = v.label;
    btn.onclick = () => toggleVibe(v.label, btn);
    grid.appendChild(btn);
  });
}

function buildDurationGrid() {
  const grid = document.getElementById("durGrid");
  DURATIONS.forEach((d, i) => {
    const btn = document.createElement("button");
    btn.className = "dur-btn";
    btn.textContent = d;
    btn.id = "dur" + i;
    btn.onclick = () => selectDuration(i, btn);
    grid.appendChild(btn);
  });
}

/* ─── Interaction ─── */

function toggleVibe(label, btn) {
  if (selectedVibes.has(label)) {
    selectedVibes.delete(label);
    btn.classList.remove("active");
  } else {
    selectedVibes.add(label);
    btn.classList.add("active");
  }
  renderSelectedBar();
  checkReady();
}

function removeVibe(label) {
  selectedVibes.delete(label);
  document.querySelectorAll(".vibe-btn").forEach(b => {
    if (b.dataset.label === label) b.classList.remove("active");
  });
  renderSelectedBar();
  checkReady();
}

function renderSelectedBar() {
  const bar = document.getElementById("selectedBar");
  if (selectedVibes.size === 0) {
    bar.innerHTML = '<span class="hint-text">No vibes selected yet</span>';
    return;
  }
  bar.innerHTML = "";
  selectedVibes.forEach(label => {
    const tag = document.createElement("div");
    tag.className = "sel-tag";
    tag.innerHTML = `${label} <span class="rm" onclick="removeVibe('${label}')">×</span>`;
    bar.appendChild(tag);
  });
}

function selectDuration(i, btn) {
  selectedDuration = i;
  document.querySelectorAll(".dur-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  checkReady();
}

function updateBudget() {
  const val = document.getElementById("budgetSlider").value;
  document.getElementById("budgetVal").textContent = BUDGET_LABELS[val];
}

function checkReady() {
  const btn = document.getElementById("ctaBtn");
  btn.disabled = selectedVibes.size < 3 || selectedDuration === null;
}

/* ─── API Call ─── */

async function getRecommendations() {
  const btn    = document.getElementById("ctaBtn");
  const budget = parseInt(document.getElementById("budgetSlider").value);

  btn.innerHTML = '<span class="spinner"></span>Finding destinations…';
  btn.disabled  = true;

  try {
    const response = await fetch("/recommend", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        vibes:    [...selectedVibes],
        budget:   budget,
        duration: selectedDuration,
      }),
    });

    const data = await response.json();
    if (data.error) { alert(data.error); return; }
    renderResults(data.results);

  } catch (err) {
    alert("Something went wrong. Make sure the Flask server is running.");
    console.error(err);
  } finally {
    btn.innerHTML = "✈️ Find my destinations";
    btn.disabled  = false;
  }
}

/* ─── Render Results ─── */

function renderResults(results) {
  const section = document.getElementById("resultsSection");
  const list    = document.getElementById("resultsList");
  const maxScore = results[0]?.score || 1;

  const rankSymbols = ["🥇", "🥈", "🥉", "4th", "5th"];
  const rankClasses = ["r1", "r2", "r3", "", ""];

  list.innerHTML = results.map((dest, i) => {
    const pct  = Math.round((dest.score / maxScore) * 100);
    const tags = dest.tags.slice(0, 4).map(t =>
      `<span class="result-tag">${t}</span>`
    ).join("");

    return `
      <div class="result-card ${i === 0 ? "top" : ""}">
        <div class="result-rank ${rankClasses[i]}">${rankSymbols[i]}</div>
        <div class="result-emoji">${dest.emoji}</div>
        <div class="result-body">
          <div class="result-name">${dest.name}</div>
          <div class="result-country">📍 ${dest.country}</div>
          <div class="result-tags">${tags}</div>
          <div class="result-why">${dest.why}</div>
        </div>
        <div class="result-score">
          <div class="score-big">${dest.score}%</div>
          <div class="score-lbl">match</div>
          <div class="score-bar">
            <div class="score-fill" style="width:${pct}%"></div>
          </div>
        </div>
      </div>`;
  }).join("");

  section.style.display = "block";
  section.scrollIntoView({ behavior: "smooth", block: "start" });
}

/* ─── Init ─── */
buildVibeGrid();
buildDurationGrid();
updateBudget();
