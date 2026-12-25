# API Reference

All endpoints are served under the `/api` prefix. Authentication uses Django session cookies with CSRF protection (`X-CSRFToken` header required on `POST`, `PATCH`, `PUT`, and `DELETE`).

## Health

| Method | Path | Permission | Description |
|---|---|---|---|
| `GET` | `/api/health` | `AllowAny` | Returns `{"status": "ok"}`. |

## Authentication

| Method | Path | Permission | Description |
|---|---|---|---|
| `GET` | `/api/auth/csrf` | `AllowAny` | Sets `csrftoken` cookie and returns `{"csrfToken": "..."}`. |
| `GET` | `/api/auth/me` | `IsAuthenticated` | Returns the current logged-in user and `student_profile` (if student). |
| `POST` | `/api/auth/register` | `AllowAny` | Student self-registration. Creates an **inactive** `STUDENT` account (`is_active: false`) and `StudentProfile`. |
| `POST` | `/api/auth/login` | `AllowAny` | Logs in with `login_id` and `password`. Rate-limited (default 5 failed attempts per 5 minutes per IP + `login_id`). Returns `401` on wrong credentials, `403` if inactive, `429` with `Retry-After` if rate-limited. |
| `POST` | `/api/auth/logout` | `IsAuthenticated` | Ends the current session. |
| `POST` | `/api/auth/change-password` | `IsAuthenticated` | Validates `current_password` and `new_password` (Django password validators) and keeps the session logged in. |

### `POST /api/auth/register` body
```json
{
  "university_id": "UGR/1234/15",
  "login_id": "",
  "full_name": "Selam Tesfaye",
  "phone": "0911000000",
  "email": "selam@example.com",
  "department": "Computer Science",
  "year": 3,
  "password": "Strong!Password1"
}
```
If `login_id` is omitted or blank, it defaults to `university_id`. Both allow `/`.

## Students & Staff Management

| Method | Path | Permission | Description |
|---|---|---|---|
| `GET` | `/api/students` | `STAFF`, `ADMIN` | List/search students. Query params: `search` (matches `login_id`, `full_name`, `email`, `phone`, `university_id`, `department`), `is_active` (`true`/`false`). |
| `POST` | `/api/students` | `STAFF`, `ADMIN` | Create a student account and `StudentProfile`. `is_active` defaults to `true`. |
| `PATCH` | `/api/students/{id}` | `STAFF`, `ADMIN` | Update allowed fields (`university_id`, `login_id`, `full_name`, `phone`, `email`, `department`, `year`, `is_active`). Role escalation is not allowed. |
| `POST` | `/api/students/{id}/activate` | `STAFF`, `ADMIN` | Activate a student account (`is_active: true`). |
| `POST` | `/api/staff` | `ADMIN` only | Create a `STAFF` user (`login_id`, `password`, `full_name`, optional `phone`, `email`). |

Passwords are validated with Django's `AUTH_PASSWORD_VALIDATORS` and never returned in API responses.

## Books, Categories & Copies

| Method | Path | Permission | Description |
|---|---|---|---|
| `GET` | `/api/categories` | `IsAuthenticated` | List all categories. |
| `POST` | `/api/categories` | `STAFF`, `ADMIN` | Create a category (case-insensitive unique `name`). |
| `GET` | `/api/books` | `IsAuthenticated` | Paginated book search (`count`, `next`, `previous`, `results`). Query params: `search` (matches title, author, ISBN, category), `category` (category ID), `page`, `page_size` (default `10`, max `100`). Includes `available_copies` and `total_copies`. |
| `POST` | `/api/books` | `STAFF`, `ADMIN` | Create a book (`title`, `category_id`, optional `isbn`, `publisher`, `publication_year`, `authors` list of names). |
| `GET` | `/api/books/{id}` | `IsAuthenticated` | Book details with `authors`, `category`, `available_copies`, `total_copies`, and physical `copies`. |
| `PATCH` | `/api/books/{id}` | `STAFF`, `ADMIN` | Edit book metadata and/or replace `authors` list. |
| `POST` | `/api/books/{id}/copies` | `STAFF`, `ADMIN` | Add a physical copy with unique `copy_code` and `status` (`available`, `damaged`, or `lost`). Manually setting `rented` returns `400`. |
| `PATCH` | `/api/copies/{id}` | `STAFF`, `ADMIN` | Update `copy_code` or `status`. Manually setting `rented` or changing status of an already-`rented` copy returns `400`. |

## Rate Settings & Borrowing

| Method | Path | Permission | Description |
|---|---|---|---|
| `GET` | `/api/settings/rates` | `STAFF`, `ADMIN` | Returns `{"current": ..., "history": [...]}` of rate settings. Seeded default: `0.50` ETB/day, `0.50` ETB/day late, `15` loan days, `1` extension, `2` max active rentals. |
| `POST` | `/api/settings/rates` | `ADMIN` only | Creates a new `RateSetting` row (`daily_rate`, `late_rate`, `loan_days`, `max_extensions`, `max_active`, optional `effective_from`). Existing rentals keep their saved rate snapshots. |
| `GET` | `/api/rentals` | `STAFF`, `ADMIN` | List rentals. Optional query params: `active` (`true`/`false`), `student_id`, `search`. |
| `POST` | `/api/rentals` | `STAFF`, `ADMIN` | Issue a copy (`student_id`, `copy_id`) inside a locked transaction (`select_for_update`). Refuses inactive students, unavailable copies, and students at `max_active` (`400`). Sets copy status to `rented`, computes `due_date = borrow date + loan_days`, and snapshots `daily_rate` and `late_rate`. Enforced by DB partial unique constraint `unique_active_rental_per_copy`. |
| `GET` | `/api/my/rentals` | `IsAuthenticated` | Returns only the currently logged-in user's rentals (with calculated `is_overdue`). |
