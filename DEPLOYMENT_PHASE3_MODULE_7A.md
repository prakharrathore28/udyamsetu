# Udyam Setu — Phase 3 Module 7A

Prepared 15 December 2026 (IST). Preparation only. No public deployment, repository initialization, migration of the original database, or paid service purchase is authorized by this runbook.

## Architecture and budget

Serve the standalone frontend and `/api/v1` from the same HTTPS origin. The production FastAPI application serves an explicit static-file allowlist and runs one Uvicorn worker. Use a managed TLS ingress and a separate TLS-protected PostgreSQL database. Keep database ingress restricted to the application where the provider supports it. Do not expose Uvicorn directly without a trusted HTTPS ingress and gateway abuse controls.

For a private preview, Render Free web + Neon Free PostgreSQL is a possible zero-base-cost combination. Render free web services sleep after 15 minutes of inactivity, can take about a minute to wake, have ephemeral filesystems and share workspace free hours and bandwidth. External database traffic can trigger Render limits. Neon Free has a 100 CU-hour monthly allowance per project, 1 GB storage and 5 GB transfer, scales to zero, and has no production SLA. Check current plan limits and region availability before signup. Render Free PostgreSQL expires after 30 days and is unsuitable for durable data. Do not use real user data for an unapproved preview.

For a small production launch, consider a paid Render web service and managed PostgreSQL, or the existing DigitalOcean single-VM plus managed PostgreSQL plan in the historical preparation document. Render's published entry web price is $7/month and paid PostgreSQL compute starts at $6/month plus storage, currently $0.30/GB-month. At 1 GB, the illustrative base is $13.30/month, about ₹1,197 at an assumed ₹90/USD. Allow roughly ₹75–₹200/month equivalent for a domain, plus tax, backup, bandwidth and any provider overages. Confirm actual pricing, recovery features and regions before committing. Render has no India region in its published region list; assess latency and data residency. DigitalOcean offers an India region at a higher base cost. Neither estimate includes Gemini usage.

Gemini is optional and remains backend-only. No billable generation was requested or performed in 7A. The configured `gemini-3.5-flash-lite` standard paid text rates are $0.30 per million input tokens and $2.50 per million output tokens, including thinking tokens. At an illustrative 1,500 input and 600 output tokens per chat, 1,000 chats cost about $1.95 or ₹176, and 10,000 about ₹1,755, at the assumed exchange rate. Actual usage, tax and additional features can change the bill. Set budget alerts and per-user quotas, and request approval before live paid testing. The UI must continue to show an honest unavailable state on provider failure. See [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite).

References checked 15 December 2026 — [Render free](https://render.com/docs/free), [Render pricing](https://render.com/pricing), [Render web services](https://render.com/hosting/web-apps), [Neon pricing](https://neon.com/pricing), [DigitalOcean pricing](https://www.digitalocean.com/pricing/managed-databases), [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage), [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing), [Open-Meteo terms](https://open-meteo.com/en/terms).

## Private backup and recovery evidence

The 7A backup is outside the project in `C:\Users\LENOVO\Documents\UdyamSetu-Private-Backups\20261215T151508Z`. Its ACL is restricted to the current Windows user and SYSTEM. `project.zip` contains the working source without caches, local secrets or previous backup material. The backend `.env` was separately protected with Windows DPAPI CurrentUser and its round trip verified. Keep the DPAPI file with the same Windows user profile or use an approved encrypted recovery mechanism for another machine. The PostgreSQL custom-format archive and SHA-256 manifest are private and must never enter Git. `pg_restore --list` and full archive decoding succeeded; this does not establish a restored database. Perform a separate isolated restore drill before launch.

## Configuration

Use a secret manager or private environment file outside the repository. `backend/.env.production.example` is a sanitized template. Inject values through the hosting platform or `UDYAM_ENV_FILE`; environment variables take precedence. Never paste actual credentials into a command, issue, screenshot or log.

| Variable | Production requirement |
| --- | --- |
| `ENVIRONMENT` | `production` |
| `DATABASE_URL` | `postgresql+psycopg://<user>:<encoded-password>@<db-host>/<database>?sslmode=verify-full&sslrootcert=system` using the provider's trusted CA and a compatible libpq. Test certificate verification on the actual host. |
| `SECRET_KEY` | Unique cryptographically random secret of at least 32 bytes, managed outside Git. Rotation invalidates existing access tokens. |
| `CORS_ORIGINS` | Exact HTTPS origin, for example `https://<approved-host>`. No wildcard or path. Same-origin hosting avoids cross-site cookies. |
| `ALLOWED_HOSTS` | Exact hostnames only, comma-separated, with no scheme or port. |
| `SUPPORT_ADMIN_EMAILS` | Only explicitly approved existing administrator email addresses. |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Backend secret and approved supported model. Leave the key unset to disable generation honestly. Never expose it to the frontend. |
| `PORT` | Platform-provided listening port. The startup script uses 10000 when unset. |
| `TRUSTED_PROXY_IPS` | Optional exact trusted ingress IPs only. Leave unset until actual ingress addresses are verified. Never use `*`. |
| `LOGGING_LEVEL` | `INFO` for production. Access logging is disabled in the startup script. |

The app enforces secure cookie/session behavior in production, an exact-origin CORS allowlist, trusted hosts and production documentation restrictions. The frontend uses same-origin API paths in production. Keep TLS termination, HTTP-to-HTTPS redirect and HSTS at the ingress too. Add gateway limits for login, registration, support and assistant endpoints. App limits are per-process and reset on restart. Until a shared store or gateway limits are proven, run one worker and one replica. Verify trusted forwarding to avoid treating all clients as one proxy or accepting spoofed addresses.

## Build and local verification

From the project root, use Node 22 and Python 3.12 on Linux for the release image. The backend lock is Linux x86-64 specific. `docker build -t udyam-setu:7a .` builds local CSS from the npm lock and installs the hashed Python lock in a non-root image. Pin base-image digests and scan the image in release CI before launch. Docker was unavailable during 7A, so image build, container startup and real HTTPS proxy behavior remain unverified.

For normal Windows development, run the existing backend from `backend` with `.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001`. From the project root run `.\backend\.venv\Scripts\python.exe .\frontend\serve_frontend.py --port 3001`. Open `http://127.0.0.1:3001/`. Only restart a positively identified project process. A stale frontend on port 3001 returned 404 for the newer agricultural JavaScript; restart that confirmed frontend and hard-refresh before browser acceptance testing. Do not stop the unrelated port 8000 process.

## Repository preparation

No Git repository was initialized or pushed. Review the root `.gitignore` and `.dockerignore` before an authorized initialization. Environment files, local databases, backups, caches, virtual environments, logs and temporary artifacts must remain excluded. Keep sanitized examples. Run `python deploy/audit-secrets.py` with the project Python environment for a working-tree check. It found no matches in this preparation, but pattern scanning cannot prove absence of secrets. Git history could not be checked because repository metadata was absent. After separate authorization, inspect `git status`, `git ls-files` and `git check-ignore` and run a redacted Git-history secret scan before pushing. Rotate any exposed secret; deleting a file alone does not remove its history.

## Database release and rollback

The original database was observed at revision `20261213_07`. The migration from `20261212_06` introduces authentication sessions. Do not reapply it or run migrations against the original database without approval. Existing accounts and password hashes must be retained. Prior to any production change, use a private credential mechanism and take a custom-format `pg_dump` of the intended database. Record its revision, table counts and archive checksum. Validate with `pg_restore --list` and archive decoding, then restore to a separately named empty isolated database and compare revision and table counts. Never use `--clean`, drop or reset on the original database.

In an approved maintenance window, first test the exact release on a restored isolated copy. From `backend`, set `UDYAM_ENV_FILE` to the private target configuration and use `python -m alembic current`, `python -m alembic heads`, and, only after approval for that target, `python -m alembic upgrade head`. Verify revision, counts and authentication against the isolated copy. A new empty hosted database also requires an explicitly approved migration and separately approved reference-data provisioning. Never reseed production automatically.

Rollback application code to the previous compatible release first. The 07 downgrade can remove session data, so do not run it against production as an automatic rollback. If schema or data recovery is needed, restore to a separate database, validate it and obtain approval for a controlled cutover. Invalidate affected sessions and require sign-in when compatibility demands it. Keep pre-release backups until recovery is confirmed.

## Udyam Times reviewed publication

Keep approved source permissions, attribution, observation dates and original URLs. Historical records are historical, and unavailable feeds must remain unavailable. Existing news, market, budget and localization snapshots are static same-origin files. Review the source registry and language coverage before release. Do not enable external sources or automatic Gemini translation.

The existing `.github/workflows/udyam-times-update.yml` is a separate ingestion workflow. GitHub Actions schedules run on the default branch, may be delayed or disabled for inactivity, and are subject to plan quotas. Keep workflow permissions minimal, review outputs and require approval before publishing. Open-Meteo use requires confirmed eligibility and attribution; do not set the non-commercial opt-in without review. No new schedule or public deployment was enabled here.

For a proposed snapshot, validate and stage outside the repository with `python deploy/prepare-snapshot-release.py --news <news.json> --market <market.json> --output <new-private-review-directory>`. Omit either input when appropriate. The tool refuses existing output, validates data and writes SHA-256 hashes for human review. Compare provenance, dates, changes and source permissions before an authorized pull request. Retain the last successful published snapshot on failure. Never publish generated data automatically.

## Security and operations checklist

- Review password hashing, 10-minute access JWTs, hashed rotating refresh tokens, secure HttpOnly host-only cookies, CSRF/origin checks, server-side session revocation and password-change invalidation. Validate cookie behavior on the real HTTPS origin. Rotation and invalidation require the approved session schema.
- Keep ownership checks on the server. Use parameterized SQLAlchemy queries and input validation. Confirm role-restricted support endpoints and per-user isolation in staging. Do not use real accounts for destructive tests.
- CSP is generated from the approved frontend and preserves existing inline handlers with hashes. Avoid broadening it. Review external font and image dependencies, privacy and licenses. HSTS is enabled in production. Verify headers and docs endpoints through the real ingress.
- Configure health probes for `/api/v1/health` and `/api/v1/health/db`, uptime alerts, private structured logs and error-rate/latency alerts. Do not log request bodies, tokens or financial details. Rate-limit at ingress and monitor 429s. Test backup retention and isolated restoration, recovery objectives and incident contacts.
- Review privacy policy, terms, financial-estimate disclaimers and government eligibility disclaimers with the responsible owner before public launch.
- Run backend, frontend, CSS and ingestion tests in CI, scan locked dependencies and images, and verify desktop/mobile with the production origin. Browser login, refresh, logout, cross-user and admin checks need authorized synthetic staging accounts. Confirm Gemini only after explicit approval for a potentially billable request.

## Release sequence and troubleshooting

1. Obtain approval for the hosting plan, region, budget, domain and repository publication. No purchases or public deployment are included in 7A.
2. Initialize and scan the repository only after approval. Build and scan the release image, pin base digests, run regression tests and stage a private release.
3. Provision a separate TLS-enabled staging database. Restore or provision approved synthetic data, verify migration and restore procedures, then test the same-origin HTTPS service.
4. Obtain separate authorization for production database migration, secret provisioning and production cutover. Apply only the approved migration with a verified backup and rollback plan.
5. Configure TLS, exact hosts/origins, trusted proxy, gateway limits, monitoring, retention and incident procedures. Verify health, authenticated flows, CSP and mobile layouts. Verify the production deployment before enabling any scheduled ingestion.

If cookies fail, check HTTPS and same-origin routing. If the database fails, check provider CA, hostname and network access privately. If the frontend is unstyled, rebuild the local CSS and check CSP errors. If Gemini fails, inspect sanitized status categories and avoid automatically replaying ambiguous generation requests. If a feed fails, retain the last successful snapshot and display its observation date.

## Verification scope

The local PostgreSQL health and migration revision were checked without modifying the original database. The backend suite included a live read-only PostgreSQL connectivity check; most other tests use isolated fixtures. Frontend, CSS and ingestion tests and a production-like local browser smoke test were run. Browser smoke covered six widths and four interface languages with CSP; it did not validate a real HTTPS deployment or authenticated production session. Live port 3001 served an outdated script path. Docker, actual public TLS, full staging restore, live authenticated staging and real Gemini generation remain acceptance gates. No user records were changed.

The backend suite passed 141 tests with one Starlette test-client deprecation warning. Frontend Python tests passed 42 and Node/CSS tests passed 57. Python compilation passed. npm audit and the OSV audit of the pinned Python runtime lock each reported zero known vulnerabilities at the time of review. The CSS release rebuild succeeded with a stale Browserslist-data warning; it removed ten unused selectors and was exercised in the production-like browser smoke test. News validation passed for 7 articles, market validation for 110 historical mandi observations and 23 MSP rows, and budget validation for 3 editions. The mandi observations are dated 2023 and must not be presented as current prices.

The live backend returned HTTP 200 for health, database health, categories, catalog and schemes. Unauthenticated protected routes returned 401. All four calculators returned 200 with saving disabled. The browser smoke test exercised navigation and language/RTL switching at 375, 390, 768, 1024, 1440 and 1920 pixels. The local production-like service returned CSP without observed browser violations or page-level overflow. Port 3001 returned 404 for the agricultural script and did not serve production CSP. No authenticated live browser session, paid generation or full restore drill was performed in this phase.
