export const API_BASE_URL = "/api";

const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS", "TRACE"]);

let cachedCsrfToken = "";

function readCookie(name) {
  const cookies = document.cookie ? document.cookie.split(";") : [];
  for (const part of cookies) {
    const trimmed = part.trim();
    if (trimmed.startsWith(`${name}=`)) {
      return decodeURIComponent(trimmed.slice(name.length + 1));
    }
  }
  return "";
}

export function clearCachedCsrfToken() {
  cachedCsrfToken = "";
}

export async function ensureCsrfToken() {
  const cookieToken = readCookie("csrftoken");
  if (cookieToken) {
    cachedCsrfToken = cookieToken;
    return cookieToken;
  }
  if (cachedCsrfToken) {
    return cachedCsrfToken;
  }
  const response = await fetch(`${API_BASE_URL}/auth/csrf`, {
    method: "GET",
    credentials: "same-origin",
  });
  if (!response.ok) {
    return "";
  }
  const data = await response.json();
  cachedCsrfToken = readCookie("csrftoken") || data.csrfToken || "";
  return cachedCsrfToken;
}

export class ApiError extends Error {
  constructor(status, data, message) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.data = data;
  }
}

export function extractErrorMessage(data, fallback = "Something went wrong.") {
  if (!data) {
    return fallback;
  }
  if (typeof data === "string") {
    const trimmed = data.trim();
    if (trimmed.startsWith("<!DOCTYPE") || trimmed.startsWith("<html")) {
      return fallback;
    }
    return trimmed;
  }
  if (typeof data.detail === "string") {
    return data.detail;
  }
  const messages = [];
  for (const [key, value] of Object.entries(data)) {
    const text = Array.isArray(value) ? value.join(" ") : String(value);
    messages.push(key === "non_field_errors" ? text : `${key}: ${text}`);
  }
  return messages.length > 0 ? messages.join(" | ") : fallback;
}

export async function apiRequest(path, options = {}) {
  const method = (options.method || "GET").toUpperCase();
  const headers = { ...(options.headers || {}) };

  let body = options.body;
  if (body !== undefined && typeof body !== "string") {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }

  if (!SAFE_METHODS.has(method)) {
    const token = await ensureCsrfToken();
    if (token) {
      headers["X-CSRFToken"] = token;
    }
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    method,
    headers,
    body,
    credentials: "same-origin",
  });

  const contentType = response.headers.get("content-type") || "";
  let data = null;
  if (contentType.includes("application/json")) {
    data = await response.json();
  } else if (response.status !== 204) {
    const text = await response.text();
    data = text || null;
  }

  if (!response.ok) {
    throw new ApiError(
      response.status,
      data,
      extractErrorMessage(data, `Request failed (${response.status})`),
    );
  }

  return data;
}
