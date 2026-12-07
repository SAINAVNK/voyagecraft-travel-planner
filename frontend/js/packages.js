/**
 * Package Explorer module: search, multi-criteria filtering, detail preview,
 * and handoff to Itinerary Builder or Booking Request workflow.
 */
import { Api, formatINR } from "./api.js";

let cachedPackages = [];

export function initPackagesModule({ onCustomizePackage, onBookPackage, showToast }) {
  const form = document.getElementById("package-filter-form");
  const resetBtn = document.getElementById("reset-filters-btn");

  const runSearch = async () => {
    const params = {
      q: document.getElementById("filter-q").value.trim(),
      season: document.getElementById("filter-season").value,
      max_budget: document.getElementById("filter-budget").value,
      max_days: document.getElementById("filter-duration").value,
      student_only: document.getElementById("filter-student").checked,
    };
    try {
      const data = await Api.getPackages(params);
      cachedPackages = data.packages;
      renderPackages(cachedPackages, { onCustomizePackage, onBookPackage });
      document.getElementById("pkg-count-label").textContent =
        `Showing ${data.count} curated package${data.count === 1 ? "" : "s"}`;
    } catch (err) {
      showToast(err.message);
    }
  };

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    runSearch();
  });

  ["filter-season", "filter-student", "filter-duration"].forEach((id) => {
    document.getElementById(id).addEventListener("change", runSearch);
  });

  resetBtn.addEventListener("click", () => {
    form.reset();
    runSearch();
  });

  runSearch();
  return { refresh: runSearch };
}

function renderPackages(packages, { onCustomizePackage, onBookPackage }) {
  const grid = document.getElementById("package-grid");
  if (!packages.length) {
    grid.innerHTML = `
      <div class="card" style="grid-column: 1 / -1; text-align:center; padding:2.5rem;">
        <h3>No matching packages found</h3>
        <p class="muted mt-1">Try increasing your max budget or switching to All Seasons.</p>
      </div>`;
    return;
  }

  grid.innerHTML = packages
    .map(
      (pkg) => `
      <article class="package-card">
        <div class="pkg-banner" style="background: ${pkg.theme_gradient};">
          <div class="pkg-banner-top">
            <span class="badge badge-glass">${pkg.season}</span>
            <span class="badge badge-glass">${pkg.duration_days} Days</span>
          </div>
          <div>
            <small style="opacity:0.9;">${pkg.destination} · ${pkg.region}</small>
            <h3 style="font-size:1.15rem; margin-top:0.15rem;">${pkg.title}</h3>
          </div>
        </div>
        <div class="pkg-body">
          <div style="display:flex; gap:0.4rem; flex-wrap:wrap;">
            ${pkg.is_student_friendly ? '<span class="badge badge-student">Student Group Friendly</span>' : ""}
          </div>
          <p class="pkg-desc">${pkg.description}</p>
          <ul class="highlight-list">
            ${(pkg.highlights || []).slice(0, 4).map((h) => `<li>${h}</li>`).join("")}
          </ul>
          <div class="pkg-footer">
            <div>
              <span class="price-tag">${formatINR(pkg.base_price_per_person)}</span>
              <span class="price-sub">est. per person</span>
            </div>
            <div style="display:flex; gap:0.45rem;">
              <button class="btn btn-secondary btn-sm" data-customize="${pkg.id}">Customize</button>
              <button class="btn btn-primary btn-sm" data-book="${pkg.id}">Book</button>
            </div>
          </div>
        </div>
      </article>
    `
    )
    .join("");

  grid.querySelectorAll("[data-customize]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const pkg = cachedPackages.find((p) => p.id === Number(btn.dataset.customize));
      if (pkg) onCustomizePackage(pkg);
    });
  });

  grid.querySelectorAll("[data-book]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const pkg = cachedPackages.find((p) => p.id === Number(btn.dataset.book));
      if (pkg) onBookPackage(pkg);
    });
  });
}
