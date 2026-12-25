import { apiRequest, clearCachedCsrfToken, ensureCsrfToken } from "./client.js";

export function fetchCsrf() {
  return ensureCsrfToken();
}

export function fetchMe() {
  return apiRequest("/auth/me");
}

export function registerStudent(payload) {
  return apiRequest("/auth/register", {
    method: "POST",
    body: payload,
  });
}

export async function loginUser(payload) {
  const user = await apiRequest("/auth/login", {
    method: "POST",
    body: payload,
  });
  clearCachedCsrfToken();
  return user;
}

export async function logoutUser() {
  const result = await apiRequest("/auth/logout", {
    method: "POST",
  });
  clearCachedCsrfToken();
  return result;
}

export function changePassword(payload) {
  return apiRequest("/auth/change-password", {
    method: "POST",
    body: payload,
  });
}
