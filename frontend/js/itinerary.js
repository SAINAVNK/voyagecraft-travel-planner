/**
 * Interactive Day-Wise Itinerary Builder & Dynamic Cost Estimator module.
 */
import { Api, formatINR } from "./api.js";

const state = {
  title: "My Custom Student Tour",
  destination: "Goa",
  season: "Winter",
  num_days: 3,
  travelers_count: 4,
  transport_mode: "Train",
  stay_tier: "3-Star",
  is_student_group: true,
  items: [
    { day_number: 1, time_slot: "10:00 AM", title: "Arrival & Check-in", category: "Stay", estimated_cost: 0, notes: "Hotel drop and freshen up" },
    { day_number: 1, time_slot: "04:00 PM", title: "Local Fort & Sunset Walk", category: "Sightseeing", estimated_cost: 350, notes: "Group sightseeing" },
    { day_number: 2, time_slot: "09:30 AM", title: "Adventure Activity Slot", category: "Adventure", estimated_cost: 1200, notes: "Guided outdoor session" },
  ],
  lastEstimate: null,
};

export function initItineraryModule({ onBookCustomItinerary, showToast }) {
  const bindInput = (id, key, transform = (v) => v) => {
    const el = document.getElementById(id);
    el.addEventListener("input", () => {
      state[key] = transform(el.type === "checkbox" ? el.checked : el.value);
      if (key === "num_days") renderDays();
      recalculateCost();
    });
    el.addEventListener("change", () => {
      state[key] = transform(el.type === "checkbox" ? el.checked : el.value);
      if (key === "num_days") renderDays();
      recalculateCost();
    });
  };

  bindInput("itin-title", "title");
  bindInput("itin-destination", "destination");
  bindInput("itin-season", "season");
  bindInput("itin-days", "num_days", (v) => Math.max(1, Math.min(15, Number(v) || 1)));
  bindInput("itin-travelers", "travelers_count", (v) => Math.max(1, Number(v) || 1));
  bindInput("itin-transport", "transport_mode");
  bindInput("itin-stay", "stay_tier");
  bindInput("itin-student", "is_student_group", Boolean);

  document.getElementById("add-activity-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const day = Number(document.getElementById("act-day").value);
    const time = document.getElementById("act-time").value.trim() || "10:00 AM";
    const title = document.getElementById("act-title").value.trim();
    const category = document.getElementById("act-category").value;
    const cost = Number(document.getElementById("act-cost").value) || 0;
    const notes = document.getElementById("act-notes").value.trim();

    if (!title) return;
    if (day > state.num_days) {
      state.num_days = day;
      document.getElementById("itin-days").value = day;
    }

    state.items.push({ day_number: day, time_slot: time, title, category, estimated_cost: cost, notes });
    e.target.reset();
    document.getElementById("act-day").value = day;
    renderDays();
    recalculateCost();
    showToast(`Added "${title}" to Day ${day}`);
  });

  document.getElementById("save-itinerary-btn").addEventListener("click", async () => {
    try {
      const saved = await Api.createItinerary({
        title: state.title || `${state.destination} Custom Plan`,
        destination: state.destination || "Custom Destination",
        season: state.season,
        num_days: state.num_days,
        travelers_count: state.travelers_count,
        transport_mode: state.transport_mode,
        stay_tier: state.stay_tier,
        is_student_group: state.is_student_group,
        created_by_name: "Student Planner",
        items: state.items,
      });
      showToast(`Itinerary #${saved.id} saved to database!`);
      loadSavedItineraries({ onBookCustomItinerary, showToast });
    } catch (err) {
      showToast(err.message);
    }
  });

  document.getElementById("book-itinerary-btn").addEventListener("click", async () => {
    try {
      const saved = await Api.createItinerary({
        title: state.title || `${state.destination} Custom Plan`,
        destination: state.destination || "Custom Destination",
        season: state.season,
        num_days: state.num_days,
        travelers_count: state.travelers_count,
        transport_mode: state.transport_mode,
        stay_tier: state.stay_tier,
        is_student_group: state.is_student_group,
        created_by_name: "Student Planner",
        items: state.items,
      });
      loadSavedItineraries({ onBookCustomItinerary, showToast });
      onBookCustomItinerary(saved);
    } catch (err) {
      showToast(err.message);
    }
  });

  syncFormFromState();
  renderDays();
  recalculateCost();
  loadSavedItineraries({ onBookCustomItinerary, showToast });

  return {
    loadFromPackage(pkg) {
      state.title = `${pkg.title} (Custom)`;
      state.destination = pkg.destination;
      state.season = pkg.season;
      state.num_days = pkg.duration_days;
      state.is_student_group = pkg.is_student_friendly;
      state.items = (pkg.default_itinerary || []).map((i) => ({ ...i }));
      syncFormFromState();
      renderDays();
      recalculateCost();
      showToast(`Loaded "${pkg.title}" into Itinerary Builder`);
    },
  };
}

function syncFormFromState() {
  document.getElementById("itin-title").value = state.title;
  document.getElementById("itin-destination").value = state.destination;
  document.getElementById("itin-season").value = state.season;
  document.getElementById("itin-days").value = state.num_days;
  document.getElementById("itin-travelers").value = state.travelers_count;
  document.getElementById("itin-transport").value = state.transport_mode;
  document.getElementById("itin-stay").value = state.stay_tier;
  document.getElementById("itin-student").checked = state.is_student_group;
}

function renderDays() {
  const container = document.getElementById("days-container");
  const daySelect = document.getElementById("act-day");
  daySelect.innerHTML = Array.from({ length: state.num_days }, (_, i) =>
    `<option value="${i + 1}">Day ${i + 1}</option>`
  ).join("");

  let html = "";
  for (let day = 1; day <= state.num_days; day++) {
    const dayItems = state.items
      .map((item, idx) => ({ item, idx }))
      .filter(({ item }) => Number(item.day_number) === day);

    const daySum = dayItems.reduce((acc, cur) => acc + Number(cur.item.estimated_cost || 0), 0);

    html += `
      <div class="day-card">
        <div class="day-header">
          <h4>Day ${day}</h4>
          <span class="muted">Activities est: <strong>${formatINR(daySum)}/person</strong></span>
        </div>
        ${
          dayItems.length
            ? dayItems
                .map(
                  ({ item, idx }) => `
              <div class="activity-row">
                <div>
                  <div style="font-weight:700; font-size:0.93rem;">
                    <span class="badge badge-student" style="margin-right:0.4rem;">${item.time_slot}</span>
                    ${item.title}
                  </div>
                  <div class="muted" style="font-size:0.8rem; margin-top:0.2rem;">
                    ${item.category}${item.notes ? " · " + item.notes : ""}
                  </div>
                </div>
                <div style="display:flex; align-items:center; gap:0.65rem;">
                  <strong>${formatINR(item.estimated_cost)}</strong>
                  <button class="btn btn-danger btn-sm" data-remove-idx="${idx}">Remove</button>
                </div>
              </div>
            `
                )
                .join("")
            : `<p class="muted">No activities planned yet for Day ${day}. Use the form above to add one.</p>`
        }
      </div>
    `;
  }

  container.innerHTML = html;
  container.querySelectorAll("[data-remove-idx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.items.splice(Number(btn.dataset.removeIdx), 1);
      renderDays();
      recalculateCost();
    });
  });
}

async function recalculateCost() {
  const activitiesPerPerson = state.items.reduce(
    (sum, item) => sum + Number(item.estimated_cost || 0),
    0
  );
  try {
    const est = await Api.estimatePricing({
      duration_days: state.num_days,
      travelers_count: state.travelers_count,
      transport_mode: state.transport_mode,
      stay_tier: state.stay_tier,
      season: state.season,
      activities_cost_per_person: activitiesPerPerson,
      is_student_group: state.is_student_group,
    });
    state.lastEstimate = est;
    renderCostBreakdown(est);
  } catch (err) {
    console.error(err);
  }
}

function renderCostBreakdown(est) {
  const box = document.getElementById("cost-breakdown-box");
  box.innerHTML = `
    <div class="cost-line">
      <span>Transport (${est.transport_mode} × ${est.travelers_count})</span>
      <strong>${formatINR(est.transport_total)}</strong>
    </div>
    <div class="cost-line">
      <span>Stay (${est.stay_tier} · ${est.rooms_needed} rm × ${est.nights} nt)</span>
      <strong>${formatINR(est.stay_total)}</strong>
    </div>
    <div class="cost-line">
      <span>Itinerary Activities (${est.travelers_count} pax)</span>
      <strong>${formatINR(est.activities_total)}</strong>
    </div>
    <div class="cost-line">
      <span>Seasonality (${est.season} × ${est.season_multiplier})</span>
      <strong>${est.season_adjustment >= 0 ? "+" : ""}${formatINR(est.season_adjustment)}</strong>
    </div>
    <div class="cost-line" style="color: var(--success);">
      <span>Discount (${est.discount_label})</span>
      <strong>-${formatINR(est.discount_amount)}</strong>
    </div>
    <div class="cost-line">
      <span>GST (5%)</span>
      <strong>${formatINR(est.tax_gst)}</strong>
    </div>
    <div class="cost-total">
      <span>Grand Total</span>
      <span>${formatINR(est.grand_total)}</span>
    </div>
    <p class="muted" style="text-align:right;">≈ <strong>${formatINR(est.per_person_cost)}</strong> per traveler</p>
  `;
}

async function loadSavedItineraries({ onBookCustomItinerary, showToast }) {
  const list = document.getElementById("saved-itineraries-list");
  try {
    const data = await Api.getItineraries();
    if (!data.itineraries.length) {
      list.innerHTML = `<p class="muted">No saved custom itineraries yet. Build one above and click Save!</p>`;
      return;
    }
    list.innerHTML = data.itineraries
      .map(
        (it) => `
      <div class="activity-row">
        <div>
          <strong>${it.title}</strong>
          <div class="muted">${it.destination} · ${it.num_days} Days · ${it.travelers_count} Travelers · ${it.items.length} activities</div>
        </div>
        <div style="display:flex; align-items:center; gap:0.5rem;">
          <strong>${formatINR(it.estimated_total)}</strong>
          <button class="btn btn-primary btn-sm" data-book-itin="${it.id}">Book</button>
          <button class="btn btn-danger btn-sm" data-del-itin="${it.id}">Delete</button>
        </div>
      </div>
    `
      )
      .join("");

    list.querySelectorAll("[data-book-itin]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const found = data.itineraries.find((i) => i.id === Number(btn.dataset.bookItin));
        if (found) onBookCustomItinerary(found);
      });
    });

    list.querySelectorAll("[data-del-itin]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await Api.deleteItinerary(Number(btn.dataset.delItin));
        showToast("Itinerary deleted.");
        loadSavedItineraries({ onBookCustomItinerary, showToast });
      });
    });
  } catch (err) {
    console.error(err);
  }
}
