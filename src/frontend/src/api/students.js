import { apiRequest } from "./client.js";

export function listStudents({ search = "", isActive = "" } = {}) {
  const params = new URLSearchParams();
  if (search.trim()) {
    params.set("search", search.trim());
  }
  if (isActive === "true" || isActive === "false") {
    params.set("is_active", isActive);
  }
  const query = params.toString();
  return apiRequest(`/students${query ? `?${query}` : ""}`);
}

export function createStudent(payload) {
  return apiRequest("/students", {
    method: "POST",
    body: payload,
  });
}

export function updateStudent(studentId, payload) {
  return apiRequest(`/students/${studentId}`, {
    method: "PATCH",
    body: payload,
  });
}

export function activateStudent(studentId) {
  return apiRequest(`/students/${studentId}/activate`, {
    method: "POST",
  });
}

export function createStaff(payload) {
  return apiRequest("/staff", {
    method: "POST",
    body: payload,
  });
}
