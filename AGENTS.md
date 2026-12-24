# Project: INFOKEN Book Rent Management System
Read docs/DESIGN.md (and docs/SRS.md once written) before changing code.
If something is missing or conflicts, ask me. Do not invent business rules.

Stack: Python 3.13, Django 5.2 LTS, Django REST Framework, PostgreSQL,
React with Vite (JavaScript), Node 24, pytest, ruff, GitHub Actions.

Rules:
- Layers: views -> services -> repositories -> models. No business rules in views.
- Every endpoint has an explicit permission class and input validation.
- Django ORM only. Never use dangerouslySetInnerHTML.
- Secrets come from environment variables. Never commit .env.
- Money is Decimal. Store UTC, show Africa/Addis_Ababa.
- Every schema change has a migration. Screens work at 360px width.
- Each feature includes unit and API tests, docs/API.md and docs/TEST_PLAN.md updates.
- Do only the task asked. Do not commit, push or merge.
- Afterwards, explain the changed files in simple English.
