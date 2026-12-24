Read AGENTS.md and docs/DESIGN.md. Set up the skeleton only, no features.
Some config files already exist: keep them and complete what is missing.
- Django project in src/backend with the apps in DESIGN.md; custom User with login_id
  BEFORE the first migration; GET /api/health.
- Load .env from the repository root with python-dotenv. Settings read SECRET_KEY,
  DEBUG, DATABASE_URL, ALLOWED_HOSTS (default localhost,127.0.0.1,testserver),
  CSRF_TRUSTED_ORIGINS, SECURE_SSL_REDIRECT (default False).
- React + Vite in src/frontend with routing, a lint script, package-lock.json,
  and a proxy of /api to http://localhost:8000.
- Multi-stage Dockerfile (Node 24 builds React; Django serves it with WhiteNoise,
  with index.html fallback; run migrate then gunicorn on $PORT), .dockerignore.
- A smoke test for /api/health in tests/integration.
Then give me the commands to run it.
