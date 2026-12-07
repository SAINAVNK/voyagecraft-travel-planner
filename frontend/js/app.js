/**
 * Main SPA Coordinator — Tab Navigation, Role Indicator, and Module Wiring.
 */
import { initPackagesModule } from "./packages.js";
import { initItineraryModule } from "./itinerary.js";
import { initBookingsModule } from "./bookings.js";
import { initAgentModule } from "./agent.js";

function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => toast.classList.remove("show"), 3200);
}

function switchTab(tabName) {
  document.querySelectorAll(".section-view").forEach((sec) => {
    sec.classList.toggle("active", sec.id === `view-${tabName}`);
  });
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
  document.getElementById("active-role-label").textContent =
    tabName === "agent" ? "Agent Workspace" : "Traveler Mode";
}

document.addEventListener("DOMContentLoaded", () => {
  let packagesMod, itineraryMod, bookingsMod, agentMod;

  bookingsMod = initBookingsModule({
    onBookingCreated: () => {
      agentMod?.refresh();
      switchTab("bookings");
    },
    showToast,
  });

  itineraryMod = initItineraryModule({
    onBookCustomItinerary: (itin) => bookingsMod.openForItinerary(itin),
    showToast,
  });

  packagesMod = initPackagesModule({
    onCustomizePackage: (pkg) => {
      itineraryMod.loadFromPackage(pkg);
      switchTab("itinerary");
    },
    onBookPackage: (pkg) => bookingsMod.openForPackage(pkg),
    showToast,
  });

  agentMod = initAgentModule({
    onPackagesChanged: () => packagesMod.refresh(),
    onBookingsChanged: () => bookingsMod.refresh(),
    showToast,
  });

  document.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const tab = btn.dataset.tab;
      switchTab(tab);
      if (tab === "agent") agentMod.refresh();
      if (tab === "bookings") bookingsMod.refresh();
    });
  });
});
