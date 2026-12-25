import { apiRequest } from "./client.js";

export function listCategories() {
  return apiRequest("/categories");
}

export function createCategory(payload) {
  return apiRequest("/categories", {
    method: "POST",
    body: payload,
  });
}

export function listBooks({ search = "", category = "", page = 1, pageSize = 10 } = {}) {
  const params = new URLSearchParams();
  if (search.trim()) {
    params.set("search", search.trim());
  }
  if (category) {
    params.set("category", String(category));
  }
  params.set("page", String(page));
  params.set("page_size", String(pageSize));
  return apiRequest(`/books?${params.toString()}`);
}

export function getBook(bookId) {
  return apiRequest(`/books/${bookId}`);
}

export function createBook(payload) {
  return apiRequest("/books", {
    method: "POST",
    body: payload,
  });
}

export function updateBook(bookId, payload) {
  return apiRequest(`/books/${bookId}`, {
    method: "PATCH",
    body: payload,
  });
}

export function addBookCopy(bookId, payload) {
  return apiRequest(`/books/${bookId}/copies`, {
    method: "POST",
    body: payload,
  });
}

export function updateBookCopy(copyId, payload) {
  return apiRequest(`/copies/${copyId}`, {
    method: "PATCH",
    body: payload,
  });
}
