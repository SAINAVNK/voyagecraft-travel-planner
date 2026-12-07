/**
 * Centralized REST API client for VoyageCraft backend.
 */
const API_BASE = "";

export async function apiRequest(path, options = {}) {
  const config = {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  };
  const response = await fetch(`${API_BASE}${path}`, config);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Request failed (${response.status})`);
  }
  return data;
}

export const Api = {
  getPackages: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== "" && v !== null && v !== undefined && v !== false) {
        qs.set(k, String(v));
      }
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiRequest(`/api/packages${suffix}`);
  },
  getPackage: (id) => apiRequest(`/api/packages/${id}`),
  createPackage: (payload) =>
    apiRequest("/api/packages", { method: "POST", body: JSON.stringify(payload) }),
  updatePackage: (id, payload) =>
    apiRequest(`/api/packages/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deletePackage: (id) => apiRequest(`/api/packages/${id}`, { method: "DELETE" }),

  estimatePricing: (payload) =>
    apiRequest("/api/pricing/estimate", { method: "POST", body: JSON.stringify(payload) }),

  getItineraries: () => apiRequest("/api/itineraries"),
  createItinerary: (payload) =>
    apiRequest("/api/itineraries", { method: "POST", body: JSON.stringify(payload) }),
  deleteItinerary: (id) => apiRequest(`/api/itineraries/${id}`, { method: "DELETE" }),

  getBookings: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) qs.set(k, v);
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiRequest(`/api/bookings${suffix}`);
  },
  createBooking: (payload) =>
    apiRequest("/api/bookings", { method: "POST", body: JSON.stringify(payload) }),
  updateBookingStatus: (id, payload) =>
    apiRequest(`/api/bookings/${id}/status`, { method: "PATCH", body: JSON.stringify(payload) }),

  getAgentStats: () => apiRequest("/api/agent/stats"),
};

export function formatINR(amount) {
  return "₹" + Number(amount || 0).toLocaleString("en-IN", { maximumFractionDigits: 0 });
}
