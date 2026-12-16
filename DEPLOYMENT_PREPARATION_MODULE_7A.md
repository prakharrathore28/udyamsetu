> Historical Phase 2 preparation. For current Phase 3 configuration, verified database revision and release steps, use [DEPLOYMENT_PHASE3_MODULE_7A.md](DEPLOYMENT_PHASE3_MODULE_7A.md).

# Udyam Setu — Phase 2 Module 7A Deployment Preparation

**Status: preparation only. No hosting account, domain, public service, or original database was changed.**

Phase 2 Module 6 is recorded as complete at the isolated testing level. Its limitations remain: migration `20261213_07` is not applied to the original `udyam_setu` database; Git history was unavailable; production HTTPS was not deployed; Gemini has not passed a current authenticated live smoke test; and the documented JWT/session rollout considerations remain.

## Recommended architecture

Use a single-origin deployment in the DigitalOcean Bangalore region:

```text
Browser — https://<approved-domain>/
  └── Nginx on a 2 GiB Droplet: TLS, HSTS after HTTPS validation, CSP/static assets,
      exact routing and IP-based abuse limits
        ├── / and /assets/* → existing standalone HTML/CSS/JS/images
        └── /api/* → Uvicorn/FastAPI on 127.0.0.1, one worker
              └── private/VPC TLS connection → managed PostgreSQL
```

This preserves the standalone frontend and makes the API same-origin. Keep the application and proxy on one 2 GiB VM initially, with the managed database separate. Nginx should listen publicly only on 80/443; Uvicorn must bind to loopback. Configure proxy headers so client-supplied forwarding headers are removed and only Nginx's trusted values are forwarded. Restrict database ingress to the application network and require TLS. The one-VM application tier is a single point of failure; configure backups, health monitoring, and a documented restore drill before launch.

Run one Uvicorn worker until limits are shared. Keep the current backend per-user assistant/plan limits and login guard. Add Nginx `limit_req` rules for login, registration, support submission, and assistant routes, sized to avoid penalizing users behind shared carrier NAT. Before adding workers, move backend counters to a shared store or enforce equivalent centralized limits at the gateway; in-process limits are neither shared nor durable.

### Hosting comparison and indicative costs

Pricing checked **13 December 2026**. USD conversions use an indicative ₹92.7024/USD quote; provider billing exchange rate, taxes, bandwidth, storage, and regional availability can change totals.

| Option | Fit and limitations | Indicative base monthly cost |
| --- | --- | ---: |
| **DigitalOcean (recommended)** | 2 GiB Droplet for Nginx + frontend + one FastAPI worker; managed PostgreSQL in BLR1; more operations work, but supports a same-origin proxy and India region. Weekly Droplet backups included as a separate priced item. | $12 VM + $15.15 1 GiB PostgreSQL + $2.40 weekly VM backup + about ₹75/mo for a `.in` renewal = **about ₹2,815/mo** before taxes/traffic. |
| **Render paid** | Less server administration and automatic TLS. Use a $7 512 MiB web service and the $19 1 GiB Postgres tier. Render's current regions include Singapore but not India. To keep same-origin paths, package the static frontend and reverse proxy with the API service or otherwise route both paths through one custom-origin service; do not split frontend/API origins without updating exact CORS/CSP. | $26 + about ₹75/mo domain = **about ₹2,485/mo** before tax, storage, and traffic. |
| **Railway Hobby** | Convenient managed app/DB workflow and a $5 minimum monthly usage commitment that includes $5 usage; resource usage beyond that is metered, so service and Postgres sizing must be estimated in its billing view. A one-time trial is not a production budget. | **At least $5/mo** plus usage over included credit, domain, taxes, and Gemini; obtain a service-specific estimate before choosing. |
| **Free tiers** | Development/preview only. Render free web services can spin down and free Postgres expires after 30 days, has no backups, and has a 1 GB limit. Railway's free credit is a trial, not ongoing production capacity. | ₹0 preview only; **not suitable for real accounts or financial/support data**. |

Price references: [DigitalOcean Droplet pricing](https://www.digitalocean.com/pricing/droplets), [DigitalOcean managed database pricing](https://www.digitalocean.com/pricing/managed-databases), [DigitalOcean backup pricing](https://docs.digitalocean.com/products/backups/details/pricing/), [DigitalOcean regional availability](https://docs.digitalocean.com/platform/regional-availability/), [Render pricing](https://render.com/pricing), [Render free-tier limits](https://render.com/docs/free), and [Railway pricing](https://railway.com/pricing).

### Gemini usage estimate

The configured model is `gemini-3.5-flash-lite`. The current Google AI pricing page lists standard text rates of $0.30 per million input tokens and $2.50 per million output tokens. At an illustrative 1,500 input + 600 output tokens per chat, 1,000 chats cost about $1.95 (approximately ₹181); 10,000 chats cost about $19.50 (approximately ₹1,807). Actual usage varies with prompt history, output length, model pricing changes, and optional grounding. No free quota is included in the budget. Add per-user limits, provider budget alerts, and a kill switch; keep the assistant honestly unavailable when the provider fails. Never automatically replay an ambiguous billable generation request.

Source: [Google Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing). Recheck live pricing and rate limits before selecting the paid tier.

## Release artifacts and reproducible build

- `package-lock.json` already locks the local Tailwind build dependencies. `npm ci` completed from that lock; `npm audit --audit-level=moderate` reported zero vulnerabilities.
- Build the CSS from the standalone frontend with `npm ci` then `npm run build:css`. The generated local stylesheet is committed alongside the HTML and assets; no Tailwind CDN is required for the production shell.
- `backend/requirements-linux-py312.lock` and `backend/requirements-dev-linux-py312.lock` are hash-pinned Linux x86_64/Python 3.12 resolutions generated from the existing runtime and dev requirement ranges. Use the runtime lock for the service image and the dev lock in release CI. Refresh with the same target/interpreter, audit the result, and rerun the suite before updating either file.
- For Linux production, create a clean Python 3.12 environment and install with hashes, for example `uv pip sync backend/requirements-linux-py312.lock`. Run tests with `backend/requirements-dev-linux-py312.lock` in CI. Do not install development dependencies in the service image.
- Checks performed for this preparation: `npm ci` passed; `npm audit` found zero vulnerabilities; CSS build passed; frontend tests passed (31/31); Python advisory audit of the hash-pinned dev lock found no known vulnerabilities. Tailwind reports that its Browserslist `caniuse-lite` dataset is stale; refresh it during an intentional lockfile update and rerun audit/tests. Do not change it only to silence the warning.
- Backend release lock audit command used `pip-audit` against the fully pinned lock with dependency resolution disabled; the lock itself contains the complete resolved dependency set. This is an advisory snapshot, not a guarantee against newly disclosed issues.

## Production environment contract

Set environment values in a secret manager or a private deployment secret file. `UDYAM_ENV_FILE` points to that file at process startup; injected environment variables override file values. Keep `.env` and `.env.*` ignored and keep the example files placeholder-only.

| Variable | Production requirement |
| --- | --- |
| `ENVIRONMENT` | Exactly `production`. |
| `DATABASE_URL` | PostgreSQL `postgresql+psycopg://` URL for the new approved production database; use a TLS-enabled connection and private endpoint. |
| `SECRET_KEY` | Random, at least 32 bytes, unique to production, held by the secret manager. |
| `CORS_ORIGINS` | Exact HTTPS origin for the site, with no path or wildcard. For same-origin frontend/API this remains the website origin. |
| `ALLOWED_HOSTS` | Exact hostname(s) only; no wildcard or port. |
| `SUPPORT_ADMIN_EMAILS` | Explicitly approved existing administrator email(s) only. |
| `GEMINI_API_KEY` | Backend secret only; omit/disable assistant generation if not approved or verified. |
| `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`, `GEMINI_THINKING_LEVEL`, `ASSISTANT_MAX_OUTPUT_TOKENS` | Reviewed model/runtime bounds; never frontend variables. |
| `AUTH_LOGIN_REQUESTS_PER_MINUTE`, `ASSISTANT_REQUESTS_PER_MINUTE` | Keep reviewed backend limits and configure gateway limits as well. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 10; configuration validation enforces this. |
| `LOGGING_LEVEL` | `INFO` or stricter. Do not log secrets, tokens, request bodies, financial values, or support content. |
| `UDYAM_ENV_FILE` | Optional path to a permission-restricted environment file; do not put its contents in shell history or command arguments. |

Production startup validation, exact-origin CORS, trusted-host validation, disabled docs, and security headers were covered by automated tests. Keep `/docs`, `/redoc`, and `/openapi.json` disabled. Frontend `--production` mode emits the project's CSP; verify it on the selected hosting stack without weakening it. HSTS is only safe after HTTPS redirects and proxy behavior are confirmed end to end. If a CDN/WAF is used, configure its own origin and trusted-proxy rules rather than trusting arbitrary `X-Forwarded-*` input.

## Database release procedure (not executed on original DB)

Migration `20261213_07` moves the expected database from `20261212_06` to `20261213_07` and adds only `auth_sessions`. It was upgraded, rolled back, and re-upgraded on `udyam_setu_security_test`; existing pre-migration table counts were unchanged. **It has not been applied to the original `udyam_setu` database.** Separate approval is required before that release operation.

When approved for a production database:

1. Put the app in maintenance mode; verify the service is targeting the intended new production database, not the local/original database. Record `alembic current`, `alembic heads`, database identity, table names, and pre-migration counts.
2. Take an encrypted custom-format `pg_dump` using a protected `PGPASSFILE` or secret manager. Restrict backup file ACLs, record backup metadata, run `pg_restore --list`, and perform a restore rehearsal into a separate database. Never print a URL/password or restore over the source.
3. Confirm the current revision is `20261212_06` (or stop and review if different). Apply `alembic upgrade 20261213_07` through the controlled migration job, then verify `alembic current`, `auth_sessions`, existing account counts, and read-only application health.
4. Start the new single-worker release, confirm health and database health, then test login, refresh, logout, session invalidation, and core authenticated reads. Existing passwords and password hashes remain compatible; old access JWTs without session IDs will be rejected, so users will need to sign in again.
5. Prefer rolling forward if application checks fail. Downgrading to `20261212_06` drops `auth_sessions` and its token/revocation history. Only do that under a separately approved recovery plan and verified backup; restoring the pre-migration backup can lose writes after its snapshot and must be a deliberate disaster-recovery action.

No database migration, backup, or restore is performed by Module 7A.

## Operations, privacy, and release gates

- **Monitoring:** Probe `/api/v1/health` and `/api/v1/health/db`; alert on repeated failures, 5xx/429 rates, auth anomalies, DB connection exhaustion, backup age/failure, and Gemini outage categories. Restrict log access/retention; redact `Authorization`, cookies, query strings, personal identifiers, and request bodies.
- **Backups/recovery:** Choose retention and RPO/RTO with the owner. Enable managed PostgreSQL recovery features, keep encrypted off-provider exports for a separately approved retention period, and rehearse isolated restores on a schedule. Do not test restoration over production.
- **Incident response:** Name an owner and backup owner; document provider outage, compromised credential, suspected data exposure, database restore, and emergency assistant-disable procedures. Keep provider console access MFA-protected and least-privileged.
- **Privacy and terms:** Before launch, publish a reviewed privacy notice describing profile, phone/email, saved business/plan, financial history, support ticket, and AI prompt data; purpose, retention/deletion practices, hosting region, subprocessors, and the Gemini provider disclosure. Obtain appropriate consent for AI data transfer and optional history storage. Have qualified counsel review applicable Indian privacy/consumer requirements; this document is not legal advice.
- **Disclaimers:** State that calculator figures are estimates, not credit offers or guaranteed outcomes; AI outputs are general guidance and not guaranteed financial, legal, or scheme decisions; scheme status/eligibility/approval must be confirmed with the official authority. Keep verification dates and unverified labels visible.
- **Repository readiness:** Git metadata is absent from the available project folder. Before release, establish/confirm the authorized remote and branch, require MFA and protected branches, inspect every ref/history with an approved secret scanner, rotate any exposed credential, and verify `.env`/database dumps are not tracked. This task did not initialize a repository or publish code.
- **Final acceptance:** Approve provider/region and budget; approve domain; approve original-database migration window; provision secret management and TLS; complete the authenticated live Gemini smoke test; validate production CSP and headers in real HTTPS browsers; run the locked Linux regression suite and PostgreSQL integration against production-like staging; confirm backups/restores and incident contacts; approve privacy/terms/disclaimers; confirm shared rate-limit approach before scaling.

## Step-by-step deployment plan for a later approved Module 7B

1. Review/approve this architecture, database region, recurring budget, owner, and domain. No purchase is included here.
2. Prepare the authorized Git remote, protected branch, clean-secret history, and release tag.
3. Build/test from clean Linux using the checked-in hash lock and `npm ci`; produce CSS with `npm run build:css`; scan locked dependencies in CI.
4. Provision only an approved staging tier and fresh staging PostgreSQL database. Inject staging-only secrets through a secret manager; test same-origin routing, CSP, HTTPS, health checks, and rate limits.
5. Exercise database backups and restore only into an isolated staging restore DB. Validate all APIs and data ownership; run migration `20261213_07` only after explicit approval for the target.
6. Conduct a single, user-approved authenticated Gemini generation smoke test, record status/latency without user prompt contents, and establish provider budgets/alerts. Do not replay ambiguous failures.
7. Complete legal/privacy, support contact, monitoring, incident response, and data-retention approvals.
8. Only after a separate Module 7B approval, schedule production migration and deployment using the runbook above; validate rollback/forward recovery and communicate the sign-in reset for existing sessions.

**Module 7B has not begun.**
