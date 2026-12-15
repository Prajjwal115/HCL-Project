document.addEventListener("DOMContentLoaded", () => {
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => navLinks.classList.toggle("open"));
    navLinks.querySelectorAll("a").forEach((a) =>
      a.addEventListener("click", () => navLinks.classList.remove("open"))
    );
  }

  loadAnalyticsData();
  configureGitHubRepoLink();
});

function configureGitHubRepoLink() {
  const btn = document.getElementById("repoLinkBtn");
  if (!btn) return;
  if (window.location.hostname.endsWith(".github.io")) {
    const owner = window.location.hostname.split(".")[0];
    const repo = window.location.pathname.split("/").filter(Boolean)[0] || "movie-ratings-box-office-analysis";
    btn.href = `https://github.com/${owner}/${repo}`;
    btn.target = "_blank";
    btn.rel = "noopener";
    btn.textContent = "View on GitHub";
  }
}

const fmtUSD = (val) => {
  if (val === null || val === undefined || Number.isNaN(val)) return "—";
  const abs = Math.abs(val);
  const sign = val < 0 ? "-" : "";
  if (abs >= 1e9) return `${sign}$${(abs / 1e9).toFixed(2)}B`;
  if (abs >= 1e6) return `${sign}$${(abs / 1e6).toFixed(1)}M`;
  return `${sign}$${Math.round(abs).toLocaleString("en-US")}`;
};

async function loadAnalyticsData() {
  try {
    const res = await fetch("./reports/analysis_results.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    renderInteractiveCharts(data);
    setupCohortTabs(data.analysis.cohorts);
  } catch (err) {
    console.warn("Could not fetch analysis_results.json dynamically:", err);
  }
}

function renderInteractiveCharts(data) {
  if (typeof Chart === "undefined") return;

  Chart.defaults.color = "#9ca3af";
  Chart.defaults.borderColor = "rgba(36, 48, 77, 0.65)";

  const genres = data.analysis.genre_summary || [];
  const top12Rev = [...genres].slice(0, 12);

  // 1. Genre Revenue & Avg Profit
  const ctx1 = document.getElementById("genreRevenueChart");
  if (ctx1) {
    new Chart(ctx1, {
      type: "bar",
      data: {
        labels: top12Rev.map((g) => g.genre_name),
        datasets: [
          {
            label: "Total Revenue ($B)",
            data: top12Rev.map((g) => +(g.total_revenue_usd / 1e9).toFixed(2)),
            backgroundColor: "rgba(229, 184, 66, 0.85)",
            borderRadius: 6,
          },
          {
            label: "Total Profit ($B)",
            data: top12Rev.map((g) => +(g.total_profit_usd / 1e9).toFixed(2)),
            backgroundColor: "rgba(16, 185, 129, 0.78)",
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "top" } },
        scales: { y: { title: { display: true, text: "$ Billions" } } },
      },
    });
  }

  // 2. Genre Average Rating
  const ratedGenres = [...genres]
    .filter((g) => g.movies_with_votes >= 50)
    .sort((a, b) => b.avg_rating - a.avg_rating);
  const ctx2 = document.getElementById("genreRatingChart");
  if (ctx2) {
    new Chart(ctx2, {
      type: "bar",
      data: {
        labels: ratedGenres.map((g) => g.genre_name),
        datasets: [
          {
            label: "Avg TMDB Rating (0-10)",
            data: ratedGenres.map((g) => g.avg_rating),
            backgroundColor: "rgba(56, 189, 248, 0.82)",
            borderRadius: 6,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        scales: { x: { min: 5.0, max: 7.2 } },
      },
    });
  }

  // 3. Yearly Box-Office Trend (1985-2016)
  const years = (data.analysis.yearly_trends || []).filter(
    (y) => y.release_year >= 1985 && y.release_year <= 2016
  );
  const ctx3 = document.getElementById("yearlyTrendChart");
  if (ctx3) {
    new Chart(ctx3, {
      type: "line",
      data: {
        labels: years.map((y) => y.release_year),
        datasets: [
          {
            label: "Total Box-Office Revenue ($B)",
            data: years.map((y) => +(y.total_revenue_usd / 1e9).toFixed(2)),
            borderColor: "#e5b842",
            backgroundColor: "rgba(229, 184, 66, 0.16)",
            fill: true,
            tension: 0.3,
            yAxisID: "y",
          },
          {
            label: "Movies Released",
            data: years.map((y) => y.movie_count),
            borderColor: "#38bdf8",
            backgroundColor: "rgba(56, 189, 248, 0.2)",
            tension: 0.3,
            yAxisID: "y1",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { position: "left", title: { display: true, text: "Revenue ($B)" } },
          y1: {
            position: "right",
            grid: { drawOnChartArea: false },
            title: { display: true, text: "Releases" },
          },
        },
      },
    });
  }

  // 4. Rating Bucket Distribution
  const buckets = data.eda.breakdowns.rating_bucket_counts || {};
  const ctx4 = document.getElementById("ratingDistChart");
  if (ctx4) {
    new Chart(ctx4, {
      type: "doughnut",
      data: {
        labels: Object.keys(buckets),
        datasets: [
          {
            data: Object.values(buckets),
            backgroundColor: [
              "#f43f5e",
              "#f59e0b",
              "#e5b842",
              "#38bdf8",
              "#10b981",
              "#a78bfa",
            ],
            borderColor: "#080c16",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "right" } },
      },
    });
  }
}

function setupCohortTabs(cohorts) {
  const buttons = document.querySelectorAll(".tab-btn[data-cohort]");
  const tbody = document.getElementById("cohortTableBody");
  if (!buttons.length || !tbody || !cohorts) return;

  const renderRows = (key) => {
    const rows = cohorts[key] || [];
    tbody.innerHTML = rows
      .map(
        (m, idx) => `
      <tr>
        <td>${idx + 1}</td>
        <td><strong>${escapeHtml(m.title)}</strong></td>
        <td>${m.release_year ?? "—"}</td>
        <td>${escapeHtml(m.primary_genre || "—")}</td>
        <td>${fmtUSD(m.budget_usd)}</td>
        <td>${fmtUSD(m.revenue_usd)}</td>
        <td><strong style="color:${m.profit_usd >= 0 ? "#10b981" : "#f43f5e"}">${fmtUSD(
          m.profit_usd
        )}</strong></td>
        <td>${m.tmdb_rating != null ? m.tmdb_rating.toFixed(1) : "—"} (${(
          m.tmdb_vote_count || 0
        ).toLocaleString()})</td>
        <td>${m.ml_avg_rating != null ? m.ml_avg_rating.toFixed(2) + " / 5" : "—"}</td>
      </tr>`
      )
      .join("");
  };

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      buttons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderRows(btn.dataset.cohort);
    });
  });

  renderRows("top_10_profit");
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
