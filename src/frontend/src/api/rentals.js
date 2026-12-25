import { apiRequest } from "./client.js";

export function getRateSettings() {
  return apiRequest("/settings/rates");
}

export function createRateSetting(payload) {
  return apiRequest("/settings/rates", {
    method: "POST",
    body: payload,
  });
}

export function listRentals({ active = "", studentId = "", search = "" } = {}) {
  const params = new URLSearchParams();
  if (active === "true" || active === "false") {
    params.set("active", active);
  }
  if (studentId) {
    params.set("student_id", String(studentId));
  }
  if (search.trim()) {
    params.set("search", search.trim());
  }
  const query = params.toString();
  return apiRequest(`/rentals${query ? `?${query}` : ""}`);
}

export function createRental(payload) {
  return apiRequest("/rentals", {
    method: "POST",
    body: payload,
  });
}

export function listMyRentals() {
  return apiRequest("/my/rentals");
}
