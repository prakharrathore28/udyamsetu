# Udyam Setu Backend

FastAPI backend for Udyam Setu. Parts 1 and 2 provide the API foundation, PostgreSQL setup, health checks, authentication, and user management. Part 3 adds the business catalog, deterministic feasibility and recommendation services, and financial calculators. Part 4 adds sourced government-scheme information, an optional multilingual AI assistant, and owner-scoped business-plan management.

## Architecture and stack

- Python 3.12, FastAPI, Pydantic Settings, SQLAlchemy 2.x, PostgreSQL, psycopg 3, and Alembic.
- JWT bearer authentication with Argon2 password hashing.
- API routes, services, schemas, and models are separated under `app/`.
- Catalog data and idempotent seed scripts are under `app/data` and `app/scripts`.
- Tests are under `tests`. Most use isolated in-memory SQLite; PostgreSQL integration is opt-in.
- Frontend endpoint mapping and request examples: [docs/FRONTEND_INTEGRATION.md](docs/FRONTEND_INTEGRATION.md).

## Setup

From this directory in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit the private `.env` and set a PostgreSQL `DATABASE_URL` and random `SECRET_KEY` of at least 32 characters. The URL uses SQLAlchemy's psycopg 3 format, for example `postgresql+psycopg://USER:PASSWORD@HOST:5432/udyam_setu`; URL-encode special characters in credentials. `.env` is ignored by Git; `.env.example` contains placeholders only. Never put database or Gemini secrets in frontend configuration.

### Environment variables

| Variable | Purpose | Default/example |
| --- | --- | --- |
| `DATABASE_URL` | PostgreSQL connection | `postgresql+psycopg://localhost/udyam_setu` |
| `SECRET_KEY` | JWT signing secret | Placeholder; configure at 32+ characters |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime | `10` (fixed by production policy) |
| `CORS_ORIGINS` | Comma-separated frontend origins | Localhost ports 3000 in example |
| `LOGGING_LEVEL` | Application logging level | `INFO` |
| `GEMINI_API_KEY` | Optional server-side Gemini credential | Placeholder only |
| `GEMINI_MODEL` | Gemini model identifier | `gemini-3.5-flash-lite` |
| `GEMINI_TIMEOUT_SECONDS` | Provider request timeout | `60` |
| `GEMINI_THINKING_LEVEL` | Model reasoning level | `low` |
| `ASSISTANT_REQUESTS_PER_MINUTE` | Per-process assistant rate limit | `10` |
| `ASSISTANT_MAX_OUTPUT_TOKENS` | Maximum output tokens | `2048` |

Install PostgreSQL 17 or another compatible supported release, start the service, create the `udyam_setu` database, and set the connection role/credentials in `.env`. Verify a live `SELECT 1` using `/api/v1/health/db`.

## Database

Run the Alembic migrations and load the idempotent Part 3 catalog seed:

```powershell
alembic upgrade head
python -m app.scripts.seed_business_catalog
```

The seeds contain 13 categories and 22 business ideas, plus five government scheme records. Seeds use stable keys and can be run again without duplicating records. Catalog financial values are indicative estimates, not promises of income or profit.

Migration `20261213_07` adds server-side refresh-token/session records. It is verified only in the isolated security-test database; do not apply it to the original `udyam_setu` database until separately approved. See the backup, migration and rollback procedure in [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md).

Authentication uses 10-minute in-memory access JWTs and opaque refresh tokens in host-only Secure/HttpOnly/SameSite cookies. Refresh tokens rotate and only SHA-256 hashes are persisted. Protected requests check session revocation and idle/absolute expiry in PostgreSQL. Refresh and logout require an exact allowed Origin and a double-submit CSRF token. Sessions expire after 7 days idle or 30 days absolute; reuse of a rotated refresh token outside the five-second concurrency grace revokes the session family. Logout revokes one session immediately; password change revokes all sessions. Existing users keep their passwords and account rows, but clients holding pre-session JWTs must sign in again after rollout.

Authentication routes include `POST /api/v1/auth/register`, `/login`, `/refresh`, `/logout`, and `/change-password`. Refresh and logout require the browser refresh cookie, exact `Origin`, and `X-CSRF-Token` matching the readable CSRF cookie. Keep the frontend and API same-origin in production where practical.

For Part 4, run:

```powershell
python -m app.scripts.seed_government_schemes
```

`GEMINI_API_KEY` is optional and must be set only in the private backend `.env` to enable AI generation. Without it, scheme browsing and manually created plans remain available; AI chat and generated plans return a clear service-unavailable response. The key is sent server-side in the provider request header. `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`, `ASSISTANT_REQUESTS_PER_MINUTE`, and `ASSISTANT_MAX_OUTPUT_TOKENS` have safe defaults in the application configuration. Never put provider keys in client code.

To enable Gemini, copy the key from Google AI Studio into the backend-root `.env` as `GEMINI_API_KEY=your-key` (replace the value locally; never commit or paste it into source code). The default model is `gemini-3.5-flash-lite`; override it with `GEMINI_MODEL` if needed. After configuring the key, run one real, short Hindi connectivity request with:

```powershell
python -m app.scripts.verify_gemini
```

The command prints only the configured model, selected language, whether the response was non-empty, and latency/category; it does not print the response or key. It sends one actual Gemini generation request. Choose another supported language with `--language en`, `--language ur`, or `--language mr`. This smoke command is intentionally separate from automated tests, which never call Gemini. The provider retries a 429 at most once and only when the response supplies a short numeric `Retry-After`; it does not retry 5xx responses or timeouts because the provider may already have processed the billable generation.

## Run

```powershell
uvicorn app.main:app --reload
```

Interactive API documentation is available in development at `/docs`. Production mode disables `/docs`, `/redoc`, and `/openapi.json`. See [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md) before deploying. The Part 3 endpoints are:

- `GET /api/v1/business-categories`
- `GET /api/v1/businesses` and `GET /api/v1/businesses/{business_id}`
- `POST /api/v1/businesses/feasibility`
- `POST /api/v1/businesses/recommendations` (authenticated)
- `POST /api/v1/businesses/saved`, `GET /api/v1/businesses/saved`, and `DELETE /api/v1/businesses/saved/{business_id}` (authenticated)
- `POST /api/v1/calculators/investment`
- `POST /api/v1/calculators/profit`
- `POST /api/v1/calculators/emi`
- `POST /api/v1/calculators/break-even`

Calculator requests are stateless unless an authenticated user explicitly sends `save_history: true`. Omitting it (or sending `false`) calculates without saving. Saved calculations are available through `GET /api/v1/financial-history`, `GET /api/v1/financial-history/{record_id}`, and `DELETE /api/v1/financial-history/{record_id}`; all history operations are authenticated and owner-scoped.

Part 4 endpoints:

- `GET /api/v1/schemes`, `GET /api/v1/schemes/{scheme_id}`, and `POST /api/v1/schemes/recommend`
- `POST /api/v1/assistant/chat` (authenticated; uses the account language unless a supported language is specified)
- `POST /api/v1/business-plans/generate` (authenticated and rate limited)
- `POST /api/v1/business-plans`, `GET /api/v1/business-plans`, `GET /api/v1/business-plans/{plan_id}`, `PUT /api/v1/business-plans/{plan_id}`, and `DELETE /api/v1/business-plans/{plan_id}` (authenticated and owner scoped)

Scheme suggestions are advisory and do not confirm eligibility, application acceptance, or funding. Some schemes are marked `requires_verification` because current continuation, state-level implementation, or document requirements could not be confirmed from current official material. Check the linked official source or the relevant implementing agency before applying. Plan financial figures are kept separate from AI-written narrative and include whether they came from user input, an existing calculator, or catalog estimates. This is not a loan approval or financial guarantee. Assistant rate limiting is process-local; deployments with multiple workers should enforce a shared limit at the gateway or with a shared store.

## Support tickets

Authenticated users can create tickets with `POST /api/v1/support/tickets`, list/search their own tickets with `GET /api/v1/support/tickets`, and read a ticket and its activity using `GET /api/v1/support/tickets/{reference_number}`. References are assigned from a database sequence. Users cannot update ticket status or access other users' tickets. Attachments are not supported.

There is no administrator role in the existing user model. To enable administrative ticket list/update/response routes, set the server-only `SUPPORT_ADMIN_EMAILS` environment variable to a comma-separated allowlist of existing account email addresses, then restart the backend. The default is empty, which denies all administrative access. The API enforces this allowlist independently of frontend visibility.

- `GET /api/v1/support/admin/tickets` (admin allowlist; search and filter)
- `PATCH /api/v1/support/admin/tickets/{reference_number}` (admin allowlist; status, priority, and/or response)

## Verification

Run the test suite with `python -m pytest -q`. Most tests use isolated SQLite. The PostgreSQL `SELECT 1` integration test is opt-in:

```powershell
$env:UDYAM_RUN_DB_INTEGRATION = "1"
python -m pytest -q tests/test_database_integration.py
Remove-Item Env:UDYAM_RUN_DB_INTEGRATION
```

This test needs a reachable PostgreSQL database and asserts `current_database()` is `udyam_setu`. AI tests are mocked and never make paid Gemini calls. Inspect migration state with `alembic current` and `alembic heads`; apply forward migrations with `alembic upgrade head`, run both seed scripts, then verify `/api/v1/health/db`.

Recommendation scores use fixed, documented weights: budget 30, local suitability 20, skills 15, space 15, risk compatibility 10, and interest match 10. Feasibility scoring is also deterministic and returns its factors and explanation; neither score is an AI prediction.

## Troubleshooting

- **Database health returns 503:** verify PostgreSQL is running, the database exists, the host/port are reachable, and the configured role can connect. Keep the full connection URL private because it can contain a password.
- **Alembic cannot connect:** restore database connectivity before running `alembic current` or `alembic upgrade head`. Never drop or reset the database as a connection fix.
- **Gemini error:** the smoke script reports a sanitized category and does not print the key or provider body. Confirm `GEMINI_API_KEY` and `GEMINI_MODEL` in the backend `.env`. Successful HTTPS connectivity does not prove that generation is available.
- **CORS error:** add the exact frontend origin to `CORS_ORIGINS` and restart FastAPI.

## Known limitations

- Gemini generation has returned timeouts and server errors in live checks; do not show AI features as available until a real response succeeds.
- PMEGP, PMFME, and DAY-NRLM scheme rows require current agency confirmation.
- Login and assistant/plan generation rate limits are process-local; multi-worker deployments need a shared limiter or gateway policy.
- Access tokens are not server-revocable, there is no refresh-token rotation, and password changes do not invalidate outstanding access tokens. See the production guide; any architectural change requires separate approval.
