/* ==========================================================================
   DSA Tracker — frontend logic (vanilla JS, Fetch API only)
   ========================================================================== */

const state = {
  currentView: "dashboard",
  currentListTag: "all",
  currentProblemId: null,
  filters: { search: "", category: "all", difficulty: "all", status: "all" },
};

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initNav();
  initMobileNav();
  initFilters();
  initModal();
  loadDashboard();
  loadCategories();
});

// ---------------------------------------------------------------------------
// Theme (dark / light)
// ---------------------------------------------------------------------------

function initTheme() {
  const saved = localStorage.getItem("dsa-tracker-theme") || "dark";
  document.documentElement.setAttribute("data-theme", saved);
  updateThemeLabel(saved);

  document.getElementById("theme-toggle").addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("dsa-tracker-theme", next);
    updateThemeLabel(next);
  });
}

function updateThemeLabel(theme) {
  document.getElementById("theme-icon").textContent = theme === "dark" ? "🌙" : "☀️";
  document.getElementById("theme-label").textContent = theme === "dark" ? "Dark mode" : "Light mode";
}

// ---------------------------------------------------------------------------
// Sidebar navigation
// ---------------------------------------------------------------------------

function initNav() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");

      const view = btn.dataset.view;
      switchView(view);

      if (view === "problems") {
        state.currentListTag = btn.dataset.list || "all";
        const titles = {
          all: ["All Problems", "Search and filter the full problem set."],
          blind75: ["Blind 75", "The original 75-problem interview prep list."],
          neetcode150: ["NeetCode 150", "The extended 150-problem roadmap."],
        };
        const [title, subtitle] = titles[state.currentListTag] || titles.all;
        document.getElementById("problems-title").textContent = title;
        document.getElementById("problems-subtitle").textContent = subtitle;
        loadProblems();
      }

      closeMobileSidebar();
    });
  });
}

function switchView(view) {
  state.currentView = view;
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.getElementById(`view-${view}`).classList.add("active");
  if (view === "dashboard") loadDashboard();
}

function initMobileNav() {
  document.getElementById("mobile-nav-toggle").addEventListener("click", () => {
    document.getElementById("sidebar").classList.toggle("open");
  });
}

function closeMobileSidebar() {
  document.getElementById("sidebar").classList.remove("open");
}

// ---------------------------------------------------------------------------
// Filters
// ---------------------------------------------------------------------------

function initFilters() {
  let debounceTimer;
  document.getElementById("search-input").addEventListener("input", (e) => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      state.filters.search = e.target.value;
      loadProblems();
    }, 250);
  });

  document.getElementById("filter-category").addEventListener("change", (e) => {
    state.filters.category = e.target.value;
    loadProblems();
  });
  document.getElementById("filter-difficulty").addEventListener("change", (e) => {
    state.filters.difficulty = e.target.value;
    loadProblems();
  });
  document.getElementById("filter-status").addEventListener("change", (e) => {
    state.filters.status = e.target.value;
    loadProblems();
  });
}

async function loadCategories() {
  try {
    const res = await fetch("/api/categories");
    const categories = await res.json();
    const select = document.getElementById("filter-category");
    categories.forEach((cat) => {
      const opt = document.createElement("option");
      opt.value = cat;
      opt.textContent = cat;
      select.appendChild(opt);
    });
  } catch (err) {
    console.error("Failed to load categories", err);
  }
}

// ---------------------------------------------------------------------------
// Problems list
// ---------------------------------------------------------------------------

async function loadProblems() {
  const params = new URLSearchParams();
  if (state.filters.search) params.set("search", state.filters.search);
  if (state.filters.category !== "all") params.set("category", state.filters.category);
  if (state.filters.difficulty !== "all") params.set("difficulty", state.filters.difficulty);
  if (state.filters.status !== "all") params.set("status", state.filters.status);
  if (state.currentListTag !== "all") params.set("list", state.currentListTag);

  try {
    const res = await fetch(`/api/problems?${params.toString()}`);
    const problems = await res.json();
    renderProblemsTable(problems);
  } catch (err) {
    console.error("Failed to load problems", err);
  }
}

function renderProblemsTable(problems) {
  const tbody = document.getElementById("problems-tbody");
  const noResults = document.getElementById("no-results");
  tbody.innerHTML = "";

  if (!problems.length) {
    noResults.style.display = "block";
    return;
  }
  noResults.style.display = "none";

  problems.forEach((p) => {
    const tr = document.createElement("tr");
    tr.addEventListener("click", () => openProblemModal(p.id));

    const statusClass = p.status.toLowerCase().replace(" ", "-");
    const diffClass = p.difficulty.toLowerCase();

    const tagsHtml = p.tags
      .map((t) => `<span class="tag-pill">${t === "blind75" ? "Blind 75" : "NeetCode 150"}</span>`)
      .join("");

    tr.innerHTML = `
      <td class="col-status"><span class="status-pill ${statusClass}">${p.status}</span></td>
      <td class="col-num">${p.leetcode_number !== null ? "#" + p.leetcode_number : "—"}</td>
      <td>${escapeHtml(p.title)}</td>
      <td class="col-cat">${escapeHtml(p.category)}</td>
      <td class="col-diff"><span class="difficulty-pill ${diffClass}">${p.difficulty}</span></td>
      <td class="col-tags">${tagsHtml}</td>
    `;
    tbody.appendChild(tr);
  });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------

async function loadDashboard() {
  try {
    const res = await fetch("/api/stats");
    const stats = await res.json();
    renderDashboard(stats);
  } catch (err) {
    console.error("Failed to load stats", err);
  }
}

function renderDashboard(stats) {
  document.getElementById("stat-total").textContent = stats.total_problems;
  document.getElementById("stat-solved").textContent = stats.solved_problems;
  document.getElementById("stat-in-progress").textContent = stats.in_progress_problems;
  document.getElementById("stat-remaining").textContent = stats.remaining_problems;
  document.getElementById("stat-streak").textContent = `${stats.daily_streak} 🔥`;

  document.getElementById("completion-pct").textContent = `${stats.completion_pct}%`;
  document.getElementById("overall-progress-fill").style.width = `${stats.completion_pct}%`;

  const b75 = stats.blind75_progress;
  document.getElementById("blind75-fraction").textContent = `${b75.solved} / ${b75.total}`;
  document.getElementById("blind75-fill").style.width = `${b75.pct}%`;

  const nc150 = stats.neetcode150_progress;
  document.getElementById("neetcode150-fraction").textContent = `${nc150.solved} / ${nc150.total}`;
  document.getElementById("neetcode150-fill").style.width = `${nc150.pct}%`;

  // Recently solved
  const recentList = document.getElementById("recent-list");
  recentList.innerHTML = "";
  if (!stats.recently_solved.length) {
    recentList.innerHTML = `<li class="empty-state">Nothing solved yet — go crack a problem! 💪</li>`;
  } else {
    stats.recently_solved.forEach((p) => {
      const li = document.createElement("li");
      li.innerHTML = `
        <span class="recent-title">${escapeHtml(p.title)}</span>
        <span class="recent-date">${p.date_solved || ""}</span>
      `;
      li.style.cursor = "pointer";
      li.addEventListener("click", () => openProblemModal(p.id));
      recentList.appendChild(li);
    });
  }

  // Category progress
  const grid = document.getElementById("category-grid");
  grid.innerHTML = "";
  stats.category_progress.forEach((c) => {
    const card = document.createElement("div");
    card.className = "category-card";
    card.innerHTML = `
      <div class="cat-name">
        <span>${escapeHtml(c.category)}</span>
        <span class="cat-count">${c.solved}/${c.total}</span>
      </div>
      <div class="progress-bar-track small">
        <div class="progress-bar-fill" style="width:${c.pct}%"></div>
      </div>
    `;
    grid.appendChild(card);
  });
}

// ---------------------------------------------------------------------------
// Problem detail modal
// ---------------------------------------------------------------------------

function initModal() {
  document.getElementById("modal-close").addEventListener("click", closeModal);
  document.getElementById("modal-overlay").addEventListener("click", (e) => {
    if (e.target.id === "modal-overlay") closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");

      if (btn.dataset.tab === "solution" && state.currentProblemId) {
        loadSolution(state.currentProblemId);
      }
    });
  });

  document.getElementById("save-progress-btn").addEventListener("click", saveProgress);
}

async function openProblemModal(id) {
  state.currentProblemId = id;
  try {
    const res = await fetch(`/api/problems/${id}`);
    if (!res.ok) throw new Error("Problem not found");
    const p = await res.json();
    populateModal(p);
    document.getElementById("modal-overlay").classList.add("open");

    // Reset to progress tab each time it's opened
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p2) => p2.classList.remove("active"));
    document.querySelector('.tab-btn[data-tab="progress"]').classList.add("active");
    document.getElementById("tab-progress").classList.add("active");
  } catch (err) {
    console.error(err);
  }
}

function populateModal(p) {
  document.getElementById("modal-title").textContent = p.title;
  document.getElementById("modal-link").href = p.url;
  document.getElementById("modal-number").textContent = p.leetcode_number !== null ? `#${p.leetcode_number}` : "No LC #";
  document.getElementById("modal-category").textContent = p.category;
  document.getElementById("modal-difficulty").textContent = p.difficulty;
  document.getElementById("modal-list-tags").textContent = p.tags
    .map((t) => (t === "blind75" ? "Blind 75" : "NeetCode 150"))
    .join(" · ");

  document.getElementById("status-select").value = p.status;
  document.getElementById("date-solved-input").value = p.date_solved || "";
  document.getElementById("notes-textarea").value = p.notes || "";
  document.getElementById("user-solution-textarea").value = p.user_solution || "";
  document.getElementById("save-status").textContent = "";

  // Reset solution tab so it reloads fresh for the newly opened problem
  document.getElementById("solution-content").style.display = "none";
  document.getElementById("solution-empty").style.display = "none";
  document.getElementById("solution-loading").style.display = "block";
}

function closeModal() {
  document.getElementById("modal-overlay").classList.remove("open");
  state.currentProblemId = null;
}

async function saveProgress() {
  if (!state.currentProblemId) return;
  const body = {
    status: document.getElementById("status-select").value,
    date_solved: document.getElementById("date-solved-input").value || null,
    notes: document.getElementById("notes-textarea").value,
    user_solution: document.getElementById("user-solution-textarea").value,
  };

  try {
    const res = await fetch(`/api/problems/${state.currentProblemId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error("Save failed");
    const updated = await res.json();

    document.getElementById("date-solved-input").value = updated.date_solved || "";
    document.getElementById("save-status").textContent = "Saved ✓";
    setTimeout(() => { document.getElementById("save-status").textContent = ""; }, 2000);

    // Keep dashboard/table fresh in the background
    if (state.currentView === "dashboard") loadDashboard();
    if (state.currentView === "problems") loadProblems();
  } catch (err) {
    console.error(err);
    document.getElementById("save-status").textContent = "Failed to save";
  }
}

async function loadSolution(id) {
  document.getElementById("solution-content").style.display = "none";
  document.getElementById("solution-empty").style.display = "none";
  document.getElementById("solution-loading").style.display = "block";

  try {
    const res = await fetch(`/api/problems/${id}/solution`);
    const sol = await res.json();

    document.getElementById("solution-loading").style.display = "none";

    if (!sol.available) {
      document.getElementById("solution-empty").style.display = "block";
      document.getElementById("solution-empty").textContent = sol.message;
      return;
    }

    document.getElementById("solution-content").style.display = "block";
    document.getElementById("sol-code").textContent = sol.code;

    const expList = document.getElementById("sol-explanation");
    expList.innerHTML = "";
    sol.explanation.forEach((step) => {
      const li = document.createElement("li");
      li.textContent = step;
      expList.appendChild(li);
    });

    document.getElementById("sol-dry-run").textContent = sol.dry_run;
    document.getElementById("sol-time").textContent = sol.time_complexity;
    document.getElementById("sol-space").textContent = sol.space_complexity;

    const altList = document.getElementById("sol-alternatives");
    altList.innerHTML = "";
    (sol.alternatives || []).forEach((a) => {
      const li = document.createElement("li");
      li.textContent = a;
      altList.appendChild(li);
    });

    const conceptsDiv = document.getElementById("sol-concepts");
    conceptsDiv.innerHTML = "";
    (sol.key_concepts || []).forEach((c) => {
      const span = document.createElement("span");
      span.className = "chip";
      span.textContent = c;
      conceptsDiv.appendChild(span);
    });

    const mistakesList = document.getElementById("sol-mistakes");
    mistakesList.innerHTML = "";
    (sol.common_mistakes || []).forEach((m) => {
      const li = document.createElement("li");
      li.textContent = m;
      mistakesList.appendChild(li);
    });
  } catch (err) {
    console.error(err);
    document.getElementById("solution-loading").style.display = "none";
    document.getElementById("solution-empty").style.display = "block";
    document.getElementById("solution-empty").textContent = "Failed to load solution.";
  }
}
