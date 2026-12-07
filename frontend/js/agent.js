/**
 * Agent Package-Management & Booking Approval Dashboard module.
 */
import { Api, formatINR } from "./api.js";

export function initAgentModule({ onPackagesChanged, onBookingsChanged, showToast }) {
  const pkgForm = document.getElementById("agent-package-form");

  pkgForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const highlightsRaw = document.getElementById("ag-highlights").value;
    const payload = {
      title: document.getElementById("ag-title").value.trim(),
      destination: document.getElementById("ag-dest").value.trim(),
      region: document.getElementById("ag-region").value.trim(),
      season: document.getElementById("ag-season").value,
      duration_days: Number(document.getElementById("ag-days").value),
      base_price_per_person: Number(document.getElementById("ag-price").value),
      transport_base: Number(document.getElementById("ag-transport").value) || 2200,
      stay_per_night: Number(document.getElementById("ag-stay").value) || 2400,
      activity_bundle: Number(document.getElementById("ag-activities").value) || 1500,
      description: document.getElementById("ag-desc").value.trim(),
      highlights: highlightsRaw.split(",").map((s) => s.trim()).filter(Boolean),
      is_student_friendly: document.getElementById("ag-student").checked,
      default_itinerary: [
        { day_number: 1, time_slot: "10:00 AM", title: "Arrival & Local Sightseeing", category: "Sightseeing", estimated_cost: 500, notes: "Curated starter day" },
      ],
    };

    try {
      await Api.createPackage(payload);
      pkgForm.reset();
      showToast("New holiday package published!");
      await refreshDashboard();
      if (onPackagesChanged) onPackagesChanged();
    } catch (err) {
      showToast(err.message);
    }
  });

  async function refreshDashboard() {
    try {
      const [stats, pkgData, bkData] = await Promise.all([
        Api.getAgentStats(),
        Api.getPackages({ include_inactive: true }),
        Api.getBookings(),
      ]);

      document.getElementById("kpi-packages").textContent = stats.total_packages;
      document.getElementById("kpi-pending").textContent = stats.pending_bookings;
      document.getElementById("kpi-revenue").textContent = formatINR(stats.confirmed_revenue);
      document.getElementById("kpi-travelers").textContent = stats.total_travelers;

      // Render Bookings Queue
      const bkBody = document.getElementById("agent-bookings-tbody");
      bkBody.innerHTML = bkData.bookings.length
        ? bkData.bookings
            .map(
              (b) => `
          <tr>
            <td><strong>${b.booking_ref}</strong></td>
            <td><strong>${b.trip_title}</strong><br><span class="muted">${b.traveler_name} (${b.travelers_count} pax)</span></td>
            <td>${b.start_date}</td>
            <td><strong>${formatINR(b.total_amount)}</strong></td>
            <td><span class="badge badge-${b.status}">${b.status}</span></td>
            <td style="display:flex; gap:0.4rem; flex-wrap:wrap;">
              <button class="btn btn-success btn-sm" data-approve="${b.id}">Confirm</button>
              <button class="btn btn-danger btn-sm" data-cancel="${b.id}">Cancel</button>
            </td>
          </tr>
        `
            )
            .join("")
        : `<tr><td colspan="6" class="muted" style="text-align:center;">No booking requests yet.</td></tr>`;

      bkBody.querySelectorAll("[data-approve]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          await Api.updateBookingStatus(Number(btn.dataset.approve), {
            status: "Confirmed",
            agent_notes: "Confirmed by Travel Agent. Voucher dispatched.",
          });
          showToast("Booking confirmed!");
          await refreshDashboard();
          if (onBookingsChanged) onBookingsChanged();
        });
      });

      bkBody.querySelectorAll("[data-cancel]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          await Api.updateBookingStatus(Number(btn.dataset.cancel), {
            status: "Cancelled",
            agent_notes: "Cancelled per availability/request review.",
          });
          showToast("Booking marked cancelled.");
          await refreshDashboard();
          if (onBookingsChanged) onBookingsChanged();
        });
      });

      // Render Package Management Table
      const pkgBody = document.getElementById("agent-packages-tbody");
      pkgBody.innerHTML = pkgData.packages
        .map(
          (p) => `
        <tr>
          <td><strong>${p.title}</strong><br><span class="muted">${p.destination} · ${p.region}</span></td>
          <td>${p.season}</td>
          <td>${p.duration_days} Days</td>
          <td><strong>${formatINR(p.base_price_per_person)}</strong></td>
          <td>
            <button class="btn btn-danger btn-sm" data-del-pkg="${p.id}">Delete</button>
          </td>
        </tr>
      `
        )
        .join("");

      pkgBody.querySelectorAll("[data-del-pkg]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          if (!confirm("Delete this holiday package?")) return;
          await Api.deletePackage(Number(btn.dataset.delPkg));
          showToast("Package removed.");
          await refreshDashboard();
          if (onPackagesChanged) onPackagesChanged();
        });
      });
    } catch (err) {
      console.error(err);
    }
  }

  refreshDashboard();
  return { refresh: refreshDashboard };
}
