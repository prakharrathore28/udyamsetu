# Udyam Setu

Udyam Setu is an independent rural business advisory and financial planning platform. It is **not an official government service** and is not affiliated with the Government of India or any government department.

## Features

- Account registration, login, profiles and server-managed refresh sessions.
- Account-scoped dashboard, saved business ideas, business plans and financial history.
- Business opportunities, recommendations and financial calculators.
- Government scheme information with verification labels and official-source links.
- Optional authenticated Gemini assistant; it is unavailable when the provider is not configured or responding.
- Support tickets and administrator controls.
- Udyam Times: source-attributed rural business and agriculture news, multilingual editions, archives, budgets and agricultural intelligence.
- English, Hindi, Urdu and Marathi interface support, including Urdu right-to-left layout.

Financial estimates are planning aids, not guaranteed income. Scheme recommendations do not confirm eligibility, funding or approval. News, mandi observations and forecasts must be read with their source, date and verification status.

## Technology stack

- Frontend: standalone HTML, CSS and JavaScript; Tailwind CSS is built locally for production.
- Backend: Python 3.12, FastAPI, Pydantic Settings, SQLAlchemy 2.x, Psycopg 3 and Alembic.
- Database: PostgreSQL.
- Tests: Pytest, Node's test runner and CSS build checks.
- Production container: Dockerfile with a single Uvicorn worker behind a trusted HTTPS ingress.

## Prerequisites

- Python 3.12
- Node.js 22 and npm
- PostgreSQL 17 or a compatible PostgreSQL release
- Docker for building the production image

## Local setup

### Backend

From the repository root in Windows PowerShell:

```powershell
if (-not (Test-Path backend\.venv)) { py -3.12 -m venv backend\.venv }
backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-dev.txt
if (-not (Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
```

Set `DATABASE_URL` and a strong, unique `SECRET_KEY` in the local, ignored `backend\.env`. Configure a **dedicated development database** before applying migrations. The example URL points at a local database name; it is not permission to migrate the existing `udyam_setu` database. Verify the target with `SELECT current_database()` and inspect `alembic current` and `alembic heads` first. Apply migrations only to the intended development database:

```powershell
Set-Location backend
alembic upgrade head
```

Do not apply migration `20261213_07` to the existing/original database without a separately approved release plan and a verified backup. See [backend production deployment notes](backend/PRODUCTION_DEPLOYMENT.md).

Start FastAPI on the local development port:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### Frontend

In another terminal from the repository root:

```powershell
python .\frontend\serve_frontend.py --port 3001
```

Open `http://127.0.0.1:3001/frontend.html.html`. The centralized API client maps local frontend ports 3001/3002 to the development backend on 8001. In production it uses same-origin `/api/v1`; no production hostname is hardcoded.

### Build local production CSS

```powershell
npm ci
npm run build:css
npm run test:css
```

The generated `frontend/assets/udyam.css` is a runtime asset and is included in the production image.

## Configuration

Use `backend/.env.example` for local development and `backend/.env.production.example` as a sanitized production template. Set production values in the hosting provider's secret manager, never in project files or frontend code.

Required production settings include:

| Variable | Purpose |
| --- | --- |
| `ENVIRONMENT` | Must be `production` |
| `DATABASE_URL` | PostgreSQL URL with verified TLS and provider CA configuration |
| `SECRET_KEY` | Unique, high-entropy server-side signing secret |
| `CORS_ORIGINS` | Exact HTTPS origins; no wildcard with credentialed requests |
| `ALLOWED_HOSTS` | Exact service hostnames |

Optional/server-only settings include `APP_NAME`, `APP_VERSION`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `SUPPORT_ADMIN_EMAILS`, `LOGGING_LEVEL`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`, `GEMINI_THINKING_LEVEL`, `AUTH_LOGIN_REQUESTS_PER_MINUTE`, `ASSISTANT_REQUESTS_PER_MINUTE` and `ASSISTANT_MAX_OUTPUT_TOKENS`. Gemini is optional; keep the key on the backend and show an honest unavailable state if generation cannot be performed. `TRUSTED_PROXY_IPS` should contain only the actual ingress proxy addresses when proxy headers are enabled.

## Tests and security checks

From the repository root:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q app
Set-Location ..
npm run test:css
$frontendTests = Get-ChildItem frontend\tests -Filter '*.test.cjs' | ForEach-Object { $_.FullName }
node --test $frontendTests
.\backend\.venv\Scripts\python.exe -m pytest -q frontend\tests
```

The optional PostgreSQL integration test performs read-only `SELECT 1` and `current_database()` checks against the configured `DATABASE_URL` and asserts that the database is named `udyam_setu`:

```powershell
Set-Location backend
$env:UDYAM_RUN_DB_INTEGRATION = "1"
.\.venv\Scripts\python.exe -m pytest -q tests/test_database_integration.py
Remove-Item Env:UDYAM_RUN_DB_INTEGRATION
```

Confirm the selected database before enabling that flag. The general test suite primarily uses isolated SQLite fixtures; those tests are not evidence of live PostgreSQL behavior. Run `python deploy/audit-secrets.py` from the repository root for a redacted source scan. It reports file/rule matches only, not secret values.

## Production deployment

Build with `docker build -t udyam-setu .`. `deploy/start-production.sh` binds Uvicorn to `0.0.0.0`, reads `PORT` (default `10000`) and runs one worker. Put the container behind an HTTPS ingress that owns TLS, redirects, HSTS and gateway abuse limits for login, registration, support and AI routes. Restrict ingress to the app and use verified TLS for PostgreSQL. Do not expose Uvicorn directly.

Production should serve the standalone frontend and `/api/v1` from one HTTPS origin. Preserve CSP, exact-origin CORS, trusted hosts/proxy rules, secure cookies, CSRF validation, rate limits and authentication protections. This repository does not define a production domain or hosting account.

Before a database release, verify and retain a database backup, confirm the target database and Alembic revision, apply only the reviewed migration, and verify health/data integrity. Roll back application code first when needed; recover schemas with a reviewed forward migration. Test restores only in an isolated database. Do not reset or reseed production data.

## Udyam Times updates

`.github/workflows/udyam-times-update.yml` schedules two runs daily at 07:00 and 19:00 IST (`30 1 * * *` and `30 13 * * *` UTC) and supports manual dispatch. The workflow validates candidate snapshots and uploads them as artifacts; it does **not** automatically publish them to the public site. Review source permissions, freshness, attribution and validation before a human-approved release. Weather refresh remains conditional on the repository owner confirming the applicable non-commercial terms. A configured workflow is not proof that a scheduled run succeeded.

## Further documentation

- [Deployment preparation](DEPLOYMENT_PHASE3_MODULE_7A.md)
- [Earlier deployment notes](DEPLOYMENT_PREPARATION_MODULE_7A.md)
- [Backend setup and API reference](backend/README.md)
- [Backend production, migration and recovery procedures](backend/PRODUCTION_DEPLOYMENT.md)
