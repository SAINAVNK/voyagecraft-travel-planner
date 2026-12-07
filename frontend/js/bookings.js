/**
 * Booking Request Workflow & Traveler Booking History module.
 */
import { Api, formatINR } from "./api.js";

let currentBookingContext = null;

export function initBookingsModule({ onBookingCreated, showToast }) {
  const modal = document.getElementById("booking-modal");
  const form = document.getElementById("booking-form");
  const closeBtn = document.getElementById("close-booking-modal");

  const closeModal = () => modal.classList.remove("open");
  closeBtn.addEventListener("click", closeModal);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!currentBookingContext) return;

    const payload = {
      traveler_name: document.getElementById("bk-name").value.trim(),
      traveler_email: document.getElementById("bk-email").value.trim(),
      traveler_phone: document.getElementById("bk-phone").value.trim(),
      booking_type: currentBookingContext.booking_type,
      package_id: currentBookingContext.package_id || null,
      itinerary_id: currentBookingContext.itinerary_id || null,
      trip_title: currentBookingContext.trip_title,
      destination: currentBookingContext.destination,
      start_date: document.getElementById("bk-date").value,
      duration_days: currentBookingContext.duration_days,
      travelers_count: Number(document.getElementById("bk-travelers").value) || 2,
      transport_mode: document.getElementById("bk-transport").value,
      stay_tier: document.getElementById("bk-stay").value,
      season: currentBookingContext.season || "All-Season",
      activities_cost_per_person: currentBookingContext.activities_cost_per_person || 0,
      is_student_group: document.getElementById("bk-student").checked,
      special_requests: document.getElementById("bk-requests").value.trim(),
    };

    try {
      const created = await Api.createBooking(payload);
      closeModal();
      form.reset();
      showToast(`Booking ${created.booking_ref} submitted! Status: Pending`);
      await refreshBookings();
      if (onBookingCreated) onBookingCreated();
    } catch (err) {
      showToast(err.message);
    }
  });

  document.getElementById("booking-status-filter").addEventListener("change", refreshBookings);
  refreshBookings();

  return {
    openForPackage(pkg) {
      currentBookingContext = {
        booking_type: "package",
        package_id: pkg.id,
        trip_title: pkg.title,
        destination: pkg.destination,
        duration_days: pkg.duration_days,
        season: pkg.season,
        activities_cost_per_person: pkg.activity_bundle,
      };
      document.getElementById("booking-modal-subtitle").textContent =
        `Package: ${pkg.title} (${pkg.destination} · ${pkg.duration_days} Days)`;
      document.getElementById("bk-student").checked = pkg.is_student_friendly;
      setDefaultDate();
      modal.classList.add("open");
    },
    openForItinerary(itin) {
      const actSum = (itin.items || []).reduce((s, i) => s + Number(i.estimated_cost || 0), 0);
      currentBookingContext = {
        booking_type: "custom",
        itinerary_id: itin.id,
        trip_title: itin.title,
        destination: itin.destination,
        duration_days: itin.num_days,
        season: itin.season,
        activities_cost_per_person: actSum,
      };
      document.getElementById("booking-modal-subtitle").textContent =
        `Custom Itinerary: ${itin.title} (${itin.destination} · ${itin.num_days} Days)`;
      document.getElementById("bk-travelers").value = itin.travelers_count;
      document.getElementById("bk-transport").value = itin.transport_mode;
      document.getElementById("bk-stay").value = itin.stay_tier;
      document.getElementById("bk-student").checked = itin.is_student_group;
      setDefaultDate();
      modal.classList.add("open");
    },
    refresh: refreshBookings,
  };
}

function setDefaultDate() {
  const d = new Date(Date.now() + 14 * 86400000);
  document.getElementById("bk-date").value = d.toISOString().split("T")[0];
}

async function refreshBookings() {
  const status = document.getElementById("booking-status-filter").value;
  const tbody = document.getElementById("traveler-bookings-tbody");
  try {
    const data = await Api.getBookings(status !== "All" ? { status } : {});
    if (!data.bookings.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="muted" style="text-align:center;">No bookings found.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.bookings
      .map(
        (b) => `
      <tr>
        <td><strong>${b.booking_ref}</strong><br><span class="muted">${b.booking_type.toUpperCase()}</span></td>
        <td><strong>${b.trip_title}</strong><br><span class="muted">${b.destination} · ${b.duration_days}d</span></td>
        <td>${b.traveler_name}<br><span class="muted">${b.traveler_email}</span></td>
        <td>${b.start_date}<br><span class="muted">${b.travelers_count} pax · ${b.transport_mode}/${b.stay_tier}</span></td>
        <td><strong>${formatINR(b.total_amount)}</strong><br><span class="muted">${formatINR(b.cost_breakdown.per_person_cost)}/pax</span></td>
        <td><span class="badge badge-${b.status}">${b.status}</span></td>
        <td><span class="muted">${b.agent_notes || "Awaiting agent review"}</span></td>
      </tr>
    `
      )
      .join("");
  } catch (err) {
    console.error(err);
  }
}
