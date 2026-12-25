# Test plan

| ID | Scenario | Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|
| HT-01 | Health check smoke test | `GET /api/health` | `200` `{"status": "ok"}` | `200` `{"status": "ok"}` (pytest) | PASS |
| AU-01 | CSRF cookie and enforcement | `POST /api/auth/login` without token, then with token from `GET /api/auth/csrf` | `403` without token, `200` with token | `403` without token, `200` with token (pytest) | PASS |
| AU-02 | Student self-registration (slash ID) | `POST /api/auth/register` with `UGR/1234/15` | `201`, `role=STUDENT`, `is_active=false`, profile created | `201`, inactive student & profile created (pytest) | PASS |
| AU-03 | Duplicate login or university ID | `POST /api/auth/register` with existing `login_id` or `university_id` | `400` field error | `400` field error on both duplicates (pytest) | PASS |
| AU-04 | Inactive student login | `POST /api/auth/login` before staff activation | `403` account inactive | `403` account inactive (pytest) | PASS |
| AU-05 | Wrong password login | `POST /api/auth/login` with wrong password | `401` invalid credentials | `401` invalid credentials (pytest) | PASS |
| AU-06 | Login rate limiting | Repeated failed `POST /api/auth/login` past limit | `429` with `Retry-After` header | `429` with `Retry-After` header (pytest) | PASS |
| AU-07 | Change password and logout | `POST /api/auth/change-password` (weak, wrong current, valid) and `POST /api/auth/logout` | `400` weak/wrong, `200` valid, session cleared on logout | Matched expected statuses; new password logs in (pytest) | PASS |
| AU-08 | Student blocked from staff/admin APIs | Student calls `GET/POST /api/students`, `PATCH`, `activate`, `POST /api/staff` | `403` on all | `403` on all 5 endpoints (pytest) | PASS |
| AU-09 | Admin creates staff; staff blocked | Admin `POST /api/staff`; staff `POST /api/staff` | `201` for admin, `403` for staff | `201` (`role=STAFF`) for admin, `403` for staff (pytest) | PASS |
| AU-10 | Staff manages students | Staff adds, searches (including `/`), filters, edits, activates students | `201`/`200` with updated student data | All operations returned expected data (pytest) | PASS |
| BK-01 | Duplicate copy code | `POST /api/books/{id}/copies` with existing `copy_code` | `400` field error | `400` `copy_code` error (pytest) | PASS |
| BK-02 | Availability count | Book with `available`, `damaged`, `lost`, and `rented` copies | `available_copies` counts only `available` copies | Count matched `available` copies only (pytest) | PASS |
| BK-03 | Block manual `rented` status | Staff creates/patches copy to `rented` or changes an already-`rented` copy | `400` status error | `400` `status` error in all 3 cases (pytest) | PASS |
| BK-04 | Search & pagination | Student searches by title, author, ISBN, category and pages results | `200` unique paginated results | Unique paginated results returned (pytest) | PASS |
| BK-05 | Student cannot edit books | Student calls `POST`/`PATCH` on categories, books, and copies | `403` on all | `403` on all 5 endpoints (pytest) | PASS |
| RN-01 | Default rate setting seeded | Read `RateSetting.objects.first()` after migration | `0.50`, `0.50`, `15`, `1`, `2` | Default row verified (pytest) | PASS |
| RN-02 | Rate settings permissions | Student/staff call `POST /api/settings/rates`; admin calls `POST` | `403` for student/staff, `201` for admin | `403` for student/staff, `201` for admin (pytest) | PASS |
| RN-03 | Borrow due date & rate snapshot | Staff issues available copy to active student | `201`, `due_date = borrow + loan_days`, copy marked `rented`, rates snapshotted | Exact due date, snapshot preserved after rate change, copy `rented` (pytest) | PASS |
| RN-04 | Borrow refusals | Inactive student, unavailable copy, student at `max_active` | `400` on each refusal | `400` on all refusals (pytest) | PASS |
| RN-05 | One active rental per copy constraint | Second active `Rental` for same copy via ORM | `IntegrityError` | `IntegrityError` raised by DB constraint (pytest) | PASS |
| RN-06 | Student sees only own rentals | Students call `GET /api/my/rentals` and `GET/POST /api/rentals` | Only own rentals returned; `403` on `/api/rentals` | Only own rentals returned; `403` on `/api/rentals` (pytest) | PASS |
