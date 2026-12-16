# Udyam Setu production hardening checklist

This is a deployment preparation guide, not approval to publish the service. No production hostname, cloud vendor, database, or paid service is assumed here.

## Production configuration

1. Create a private production environment file from `.env.production.example`, set the process variable `UDYAM_ENV_FILE` to its path before the application starts, or inject each setting through the deployment secret manager. `UDYAM_ENV_FILE` is read at process startup; environment variables still override file values. Never put secrets in the frontend, image, command line, or source control.
2. Set `ENVIRONMENT=production`, a PostgreSQL `DATABASE_URL` using `postgresql+psycopg://`, and a random `SECRET_KEY` with at least 32 bytes. Generate a candidate locally with `python -c "import secrets; print(secrets.token_urlsafe(48))"`; store it in the secret manager and do not paste it into reports or logs.
3. Replace the example values in `CORS_ORIGINS` and `ALLOWED_HOSTS` with the exact deployed HTTPS origin and hostname. Wildcards, HTTP origins, paths, and mismatched hosts are rejected at startup. For a same-origin frontend, `CORS_ORIGINS` still must name that exact frontend origin.
4. `frontend/api-client.js` uses `https://<same-host>/api/v1` on non-loopback production hosts. If the API is intentionally hosted separately, set `UDYAM_API_CONFIG.baseUrl` through deployment-specific frontend configuration and allow only that exact HTTPS origin in both backend CORS and `UDYAM_CSP_CONNECT_ORIGINS`. Do not commit a guessed API URL.
5. Keep `GEMINI_API_KEY` server-side. If real Gemini generation has not passed a live deployment smoke test, keep the assistant marked unavailable to users.

The production server disables `/docs`, `/redoc`, and `/openapi.json`, applies exact `TrustedHostMiddleware`, and adds security headers. API responses are marked `Cache-Control: no-store`.

## HTTPS and process startup

Terminate TLS at a maintained reverse proxy or managed ingress. Redirect HTTP to HTTPS there, enable HSTS only after confirming HTTPS is enforced for the complete hostname scope, and have the proxy strip client-supplied forwarding headers before setting its own. Trust forwarded headers only from that proxy. Example for a proxy on the same host:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8001 --workers 1 --proxy-headers --forwarded-allow-ips=127.0.0.1 --no-access-log
```

Use a process supervisor/container orchestrator to restart unhealthy processes. Keep the API bound to a private interface. Do not expose the development frontend server publicly. Serve the HTML and generated CSS through the production web server with immutable caching for versioned assets and revalidation/no-store for the HTML shell as appropriate.

Rate limits currently run in process: login is limited per client IP; authenticated assistant and plan generation are limited per user. These counters are not shared across workers and reset on restart. Keep one worker until a shared gateway limiter is configured, or configure equivalent distributed gateway limits before scaling. Configure gateway limits for registration, support submission, and other abuse-sensitive routes as well. The frontend server's CSP permits only same-origin API requests by default.

## Frontend CSS and policy

Install the locked root npm dependencies with `npm ci`, then run `npm run build:css`. Commit the generated `frontend/assets/udyam.css` alongside its Tailwind input/config so production does not need the Tailwind CDN or a runtime compiler. The stylesheet build uses local Tailwind 3 tooling and the forms plugin to preserve the current standalone UI. Rebuild when HTML/JavaScript utility classes change.

The frontend server's `--production` mode emits a Content Security Policy built from hashes of the current inline blocks and static event handlers; it does not allow `unsafe-inline`. Live-data actions use `data-*` delegation. Google Fonts and the Wikimedia emblem remain explicit external sources. Prefer mirroring/hosting these assets locally before adopting a stricter self-only policy. Validate CSP in report-only mode on the final host before enforcing it if the hosting stack is changed; check all navigation, forms, catalog images, language controls, profile, support, AI, and plans. CORS and CSP are separate policies and must both match any cross-origin API.

## Database safety, backup and restore

- Migration `20261213_07` adds `auth_sessions` and is approved and verified only on the isolated `udyam_setu_security_test` database. It is **not applied** to the original `udyam_setu` database. Obtain separate approval before applying it there.
- Before any production migration, capture `alembic current`, verify the target database identity, take a permission-restricted and encrypted PostgreSQL backup, and validate its custom-format manifest. Supply credentials through a restricted `PGPASSFILE` or secret manager, never a password argument or printed URL.
- Example after setting `PGPASSFILE` to a protected file and confirming the database target:

```powershell
pg_dump --format=custom --no-owner --file <protected-path> --dbname <approved-database>
pg_restore --list <protected-path>
alembic current
alembic heads
alembic upgrade head
alembic current
```

- A rollback of `20261213_07` drops `auth_sessions` and therefore deletes refresh-session hashes/revocation records. Do not downgrade a live deployment without a maintenance window, a verified backup, and a plan to force re-authentication; restoring the old application would otherwise remove immediate token revocation. The isolated rollback/re-upgrade was tested with no changes to pre-existing table counts.
- Monitor backup age, completion, size, and retention. Perform restore drills only into a separate isolated database, never over production. Verify Alembic revision, expected tables, row counts/checksums for relevant tables, and application reads before accepting a restore.
- Use a least-privilege runtime database role. Separate migration credentials from the application role when operationally possible. Keep the database on a private network and enable TLS for remote database connections.

## Monitoring and logs

`/api/v1/health` checks process health and `/api/v1/health/db` performs a database query. Monitor both from the private service network and alert on repeated failures, elevated 5xx/429 rates, authentication anomalies, database pool exhaustion, Gemini failure categories, and backup age. Add a metrics/trace backend only after selecting and approving hosting and retention.

Application log messages avoid passwords, bearer tokens, provider keys, request bodies, and database URLs. Keep Uvicorn access logs disabled or configure the proxy/logger to redact query strings, authorization headers, cookies, and personal identifiers. Restrict log access and retention. Configure structured log shipping and alert routing at the deployment layer; do not log financial inputs or support message contents.

## Dependency controls

- Run `npm ci`, `npm audit`, and `npm run build:css` in release CI. Review exact `package-lock.json` changes and refresh the Browserslist dataset as part of the normal lockfile update process.
- `requirements-linux-py312.lock` and `requirements-dev-linux-py312.lock` are hash-pinned Python 3.12 Linux x86_64 resolutions generated from `requirements.txt` and `requirements-dev.txt`. Install the runtime lock in the service image and use the dev lock only in CI. Refresh both with the target platform/interpreter, audit, and rerun tests before changing them.
- Run `pip-audit` (or an approved equivalent) against the resolved lock before release and on a scheduled cadence. The Module 7A lock scan found no known vulnerabilities in the current resolved development lock; advisories can change, so rerun in CI. Do not treat a successful install as a vulnerability scan.

See the complete architecture, current price assumptions, production environment contract, and release checklist in [DEPLOYMENT_PREPARATION_MODULE_7A.md](../DEPLOYMENT_PREPARATION_MODULE_7A.md).

## Authentication sessions

Access JWTs expire after 10 minutes and remain in frontend memory. Each JWT is bound to a server-side session checked on every protected request, so logout, refresh-token reuse detection, idle/absolute expiry, and password changes invalidate access immediately. Refresh credentials are opaque, stored only as SHA-256 hashes, rotated on use, and carried in host-only `Secure`, `HttpOnly`, `SameSite=Lax` cookies. The absolute session lifetime is 30 days; idle lifetime is 7 days. A five-second consumed-token grace returns 409 for a concurrent refresh and does not revoke the family; reuse after that window revokes the session family. Refresh/logout require an exact configured `Origin` and matching double-submit CSRF cookie/header. Credentialed CORS is exact-origin only.

The migration and implementation were exercised only against `udyam_setu_security_test`. Existing account credentials and password hashes were not changed. Deployment of migration `20261213_07` to `udyam_setu` remains a separately approved launch step. Tokens issued by the pre-session implementation lack a session identifier and will require users to sign in again after rollout; account passwords and records remain compatible. The session table retains a hash row for each rotation until the session expiry so reuse can be detected; schedule reviewed cleanup of expired rows and monitor table growth.

## Repository and release evidence

The project workspace available for this hardening task has no Git metadata. Git history and tracked-secret history therefore could not be audited. Verify repository history and run a secret scanner on the actual remote repository and all refs before release. This limitation is not evidence that no credential was ever committed.

## Required release acceptance

- Exact production host/origin, TLS policy, secret manager, database host, backup retention, monitoring owner, and incident contact are approved and configured.
- Python dependencies are locked and vulnerability-scanned; frontend lockfile audit is clean.
- A production-like PostgreSQL restore drill succeeds in an isolated database.
- Full backend/frontend regression, PostgreSQL integration, and authenticated end-to-end checks pass on the production-like deployment.
- CSP and security headers are verified in a real browser at desktop/mobile sizes; logs and monitoring are checked for sensitive data.
- JWT session limitations are resolved or explicitly accepted by the security owner.
- No public deployment is performed as part of Module 6.
