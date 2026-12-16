# Udyam Times news operations — Phase 3 Module 6

Module 5 remains implemented with its source and verification limitations. Budget, market and editorial impact snapshots are reviewed separately. The news workflow never updates those files.

## Current state

The workflow is prepared in .github/workflows/udyam-times-update.yml. This checkout has no Git metadata, so no GitHub repository, Actions run, publication or remote history has been verified. No repository was initialized or pushed. The registry's scheduled_ingestion_enabled remains false for this local checkout. A snapshot's update mode records how its last attempt was made, and does not certify that a schedule is currently active.

Only the four previously approved PIB RSS URLs in the registry and the script's exact allowlist can be fetched. RBI, AGMARKNET, e-NAM, IMD, NDDB and other unapproved sources remain disabled. Review PIB attribution and third-party exclusions before changing any permitted fields. No article pages, paid APIs, Gemini or databases are fetched.

## Local operation

From the project root, using Python 3.11 or newer:

    backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py --check-only
    backend\.venv\Scripts\python.exe frontend\scripts\validate_udyam_times_news.py

To update the local news snapshot after review:

    backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py
    backend\.venv\Scripts\python.exe frontend\scripts\validate_udyam_times_news.py

Use --snapshot <path> with a copy of the valid news JSON for isolated testing. Exit 0 means all feeds were checked successfully, including valid empty feeds. Exit 2 means at least one source or local validation failed. Check the per-source report; a partial result can contain valid new articles. The check-only option never writes.

## GitHub Actions

After separate approval to create or use a repository and upload the reviewed files, enable Actions in repository Settings. The workflow must be on the default branch. It schedules 01:30 and 13:30 UTC, corresponding to 07:00 and 19:00 IST, and supports Run workflow on the default branch. GitHub schedules can be delayed or dropped under load; inactive public repositories can have scheduled workflows disabled. Inspect Actions → Udyam Times news update → the run → Fetch approved PIB feeds and the artifact step.

The job is limited to 12 minutes, uses a single concurrency group and does not cancel a running update. GitHub may replace an older pending run with a newer one. It has read-only contents and actions permissions. Checkout and artifact upload are pinned to full commit SHAs. The job does not push, deploy or change repository visibility. A failed source makes the run fail after a validated artifact is uploaded when possible. Source reports contain counts and sanitized error categories.

The latest retained artifact is restored on the next run only when its recorded baseline hash matches the checked-in news snapshot. A changed checked-in snapshot takes precedence. Artifact retention is 30 days; after expiry the repository baseline is used. Retain reviewed snapshots in version control or another approved backup before expiry. An invalid artifact or baseline stops the job. The artifact contains only udyam-times.json and a baseline hash.

## Publishing to a future frontend

Download the udyam-times-validated artifact from the run. Inspect source checks, dates and article links. Validate its JSON with:

    python frontend/scripts/validate_udyam_times_news.py path/to/udyam-times.json

After review and separate publication approval, replace only frontend/assets/udyam-times.json in the frontend release and commit it through the normal reviewed process. Keep the preceding valid version. The workflow intentionally does not publish automatically. An approved future Pages deployment can consume the validated artifact directly in a dedicated Pages workflow with narrowly scoped pages:write and id-token:write permissions. Configure and review that deployment separately.

A push using GITHUB_TOKEN does not trigger ordinary push workflows or a branch-based Pages build. Use an explicitly authorized workflow_dispatch or repository_dispatch, or deploy Pages in the same approved workflow. Do not introduce a personal access token merely to trigger a build. See:
https://docs.github.com/en/actions/concepts/security/github_token
https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

GitHub Pages hosts static files only. FastAPI and PostgreSQL require separate secure hosting. Before a Pages release, prepare a project-path-aware static build, including relative asset URLs and the HTML entry point, and configure the approved HTTPS API origin and exact CORS/cookie policy. Verify all modules under the actual Pages base path. No Pages deployment is configured here.

## Retention and recovery

The news snapshot retains at most 500 articles and 120 edition dates. When the cap is reached, older articles are pruned and edition references to those articles are removed. Undated items are ordered by observation time behind dated items; an observation time is never used as a publication date. Preserve older editions in reviewed backups if long-term archives are required.

A valid empty feed retains prior articles. A failed source retains its previous successful timestamp and records the failed attempt. Complete failure preserves articles and the last successful update. Writes use a temporary file and atomic replacement after validation. A local directory lock prevents concurrent writers. After a crash, confirm no ingestion process is running before manually removing only the stale .udyam-times.json.lock directory.

To recover, pause the workflow, download a known valid artifact or retrieve a reviewed version from source control, validate it, and restore only the news JSON. Re-run the manual workflow after correcting the source issue. Never substitute an invented headline. To disable a source, set its ingestion_enabled to false in the registry and review the change. The exact URL allowlist still applies.

## Usage and cost

Standard GitHub-hosted runners are free for public repositories. Private repositories use plan-dependent included minutes and artifact storage; overages can incur charges. Review billing and set a budget before enabling a schedule. Two runs per day are roughly 60–62 runs per month, plus manual runs. Artifact storage also counts toward limits. See https://docs.github.com/en/actions/concepts/billing-and-usage .
