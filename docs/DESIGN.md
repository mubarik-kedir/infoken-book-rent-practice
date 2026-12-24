# Design
## Folders
src/backend: manage.py, config/, apps/{core,accounts,books,rentals,payments,reports}
src/frontend/src: api, components, pages, context, routes
tests/unit, tests/integration

## Roles
ADMIN: everything, creates staff, changes rates. STAFF: students, books, rentals,
returns, payments, reports. STUDENT: search books, own rentals and payments.

## Business rules (0.50 ETB and 15 days are from the proposal; the rest are assumptions)
Rate 0.50 ETB per book per day; loan 15 days; fee days at least 1; late rate 0.50 ETB;
one 15-day extension, not when overdue; max 2 active rentals; students self-register,
staff verifies and activates. Keep values in a settings table.

## Tables (3NF)
User(login_id unique, allows "/", password, full_name, phone, email, role, is_active)
StudentProfile(user 1-1, university_id unique, department, year)
Category(name), Author(name), BookAuthor(book, author)
Book(title, isbn, category, publisher, publication_year)
BookCopy(book, copy_code unique, status: available|rented|damaged|lost)
Rental(copy, student, issued_by, borrowed_at, due_date, returned_at, daily_rate, late_rate)
RentalExtension(rental, old_due_date, new_due_date, approved_by, created_at)
Payment(rental, amount, method, receipt_no unique, received_by, paid_at)
RateSetting(daily_rate, late_rate, loan_days, max_extensions, max_active, effective_from)
One active rental per copy (database constraint). Overdue is calculated.

## API (prefix /api)
auth: GET csrf, GET me, POST register|login|logout|change-password
GET/POST students, PATCH students/{id}, POST students/{id}/activate, POST staff
GET/POST books, GET/PATCH books/{id}, POST books/{id}/copies, PATCH copies/{id}, GET/POST categories
GET/POST rentals, POST rentals/{id}/return|extend, GET my/rentals
GET/POST payments, GET payments/{id}/receipt, GET my/payments, GET/POST settings/rates
GET reports/dashboard|inventory|overdue|rentals|income, GET health

## Requirements
FR-01 register (inactive until activated); 02 login/logout/password; 03 role checks;
04 admin creates staff; 05 manage students; 06 manage books and copies; 07 search and
availability; 08 record borrowing and due date; 09 block unavailable copy; 10 rental
limit; 11 returns; 12 extensions; 13 fees; 14 payments and balances; 15 receipts;
16 overdue list; 17 student history; 18 dashboard and reports.
