# Udyam Times - Module 7A.2 Operations

## Current source and reuse status

The news snapshot contains 31 publishable PIB headlines from the four existing PIB regional RSS checks and the public PIB release index. It also retains five earlier RBI headlines in the local data archive. They are excluded from latest news and release bundles. No new RBI updates are fetched. RBI's [website policy](https://rbi.org.in/scripts/Disclaimer.aspx) allows accurate attributed reproduction, but requires prior permission for internal links and written notification for homepage links. Public display of those links is therefore disabled pending permission. The five old records remain preserved in the local snapshot.

PIB's [copyright policy](https://www.pib.gov.in/ContentPage.aspx?lang=2&menuid=19&reg=48) allows accurate, attributed reuse excluding third-party material. The newly used public release index links to official PIB releases. The adapter reads a maximum of 30 release pages per run, retains only headline, release URL, publisher timestamp and category, and waits one second between detail requests. It does not store article bodies. PIB timestamps without an explicit timezone are marked as IST-assumed. Review selected headlines before each publication.

SIDBI's public press-release page loads, but its own DataTables JSON endpoint returned HTTP 403 and is disabled. SEBI's RSS is advertised, but TLS validation failed in this environment, so it remains disabled. APEDA's /feed returned HTML and its terms restrict republication without written permission. ICAR's archive page loads, but its general copyright terms require permission and its media-release exception needs scope confirmation before automated use. DAHD also requires prior permission. Fisheries, CBIC, MNRE, NABARD and MP portals could not be reached in this environment. GST Council's copyright page requires prior permission. None are ingested.

## News and freshness

A reviewed local snapshot refresh completed on 16 Dec 2026 at 11:24 IST (2026-12-16T05:54:04Z). It contains 38 stored records, including five historical RBI records whose links and headlines are excluded from the public page and release bundles. The permitted PIB snapshot has 33 records: 21 dated official PIB release-index headlines and 12 undated PIB RSS headlines. Undated entries remain outside the latest/breaking feed.

The read-only source check fetched 20 Delhi RSS entries, parsed 20, found 2 relevant but undated entries, and rejected 18 as irrelevant. Bhopal, national and Mumbai RSS checks each returned zero entries. The PIB public release index returned 21 dated relevant release pages with zero detail failures. Two entries were new to the snapshot and duplicates were suppressed.

Freshness is calculated from publisher publication timestamps, never from fetch time. At the snapshot time, 14 dated headlines were within 24 hours and 21 were within 72 hours. The oldest and newest dated headlines were 2026-12-13T09:13:00Z and 2026-12-16T05:14:00Z. PIB pages omit a timezone for these timestamps, so the adapter explicitly marks the display as IST assumed.

Primary-category counts are shown as total publishable records / within 24 hours / within 72 hours. The 72-hour window includes the 24-hour items.

| Sector | Total | 24 h | 72 h |
| --- | ---: | ---: | ---: |
| Agriculture and farmers | 7 | 2 | 3 |
| Dairy and livestock | 0 | 0 | 0 |
| Fisheries and poultry | 0 | 0 | 0 |
| MSME and manufacturing | 4 | 2 | 3 |
| Banking and finance | 4 | 2 | 3 |
| Exports and trade | 5 | 1 | 2 |
| Government schemes and subsidies | 0 | 0 | 0 |
| Union and state budgets | 0 | 0 | 0 |
| Taxation and GST | 0 | 0 | 0 |
| Technology and startups | 4 | 2 | 3 |
| Rural entrepreneurship | 0 | 0 | 0 |
| Renewable energy | 0 | 0 | 0 |
| Transport and logistics | 4 | 2 | 3 |
| Retail and wholesale | 0 | 0 | 0 |
| Food processing | 0 | 0 | 0 |
| Employment and skills | 3 | 2 | 2 |
| Weather and agricultural advisories | 0 | 0 | 0 |
| Regional (not confirmed as Madhya Pradesh) | 2 | 2 | 2 |
| Madhya Pradesh-specific regional news | 0 | 0 | 0 |

The coverage target of three to five recent stories per sector is not met. Empty categories show an availability state rather than invented coverage. Regional classification alone is not treated as proof of Madhya Pradesh coverage.

## Twice-daily workflow

GitHub Actions is configured for 07:00 and 19:00 IST, using 30 1 * * * and 30 13 * * * UTC, plus manual dispatch. It fetches, validates, and uploads a staged artifact only. It does not push, deploy, or publish publicly. GitHub has not run the schedule in this local checkout. A successful repository setup and public release still require authorization and verification.

An edition ID is derived from the original GitHub workflow run creation timestamp and scheduled cron, so reruns and delayed jobs reuse the same ID. A candidate edition is recorded only when at least one dated relevant release is present. Previous validated snapshots are retained on source failures. The UI shows the candidate label, last successful check, next local scheduled slot, countdown, and delayed status. The schedule is a target, not an SLA.

## Manual verification

From the project root:

    .\backend\.venv\Scripts\python.exe .\frontend\scripts\ingest_udyam_times.py --check-only
    .\backend\.venv\Scripts\python.exe .\frontend\scripts\validate_udyam_times_news.py

For a reviewed staging update, copy frontend\assets\udyam-times.json to a review folder outside the repository, then run:

    .\backend\.venv\Scripts\python.exe .\frontend\scripts\ingest_udyam_times.py --snapshot C:\path\to\review\udyam-times.json
    .\backend\.venv\Scripts\python.exe .\frontend\scripts\validate_udyam_times_news.py C:\path\to\review\udyam-times.json

Inspect the diff, source permissions, headline accuracy, timezone flags, categories, language cache and candidate-edition metadata. Prepare a filtered local release bundle only after review:

    .\backend\.venv\Scripts\python.exe .\frontend\scripts\prepare_udyam_times_release.py --candidate C:\path\to\review\udyam-times.json --output C:\path\outside\repo\udyam-times-release --confirm-review

The bundle is checksummed, excludes sources without current permission, and requires a separate manual publication step. The script cannot publish, push to GitHub, change databases, or overwrite its input.

## Translation and limitations

The current 33 permitted records have the following translation coverage: English has 22 original English headlines and 11 reviewed official English variants; Hindi has 17 official variants and 16 unavailable; Urdu has 29 official variants and 4 unavailable; Marathi translations are unavailable for all 33. The two newly added stories have English originals and no verified Hindi, Urdu or Marathi translation. The UI labels these gaps and provides the original source. No translation API, paid request or Gemini request is used.

Coverage targets of 3-5 recent stories per sector are not met. Frontend labels show empty or unavailable states rather than invented stories. The workflow and static snapshots require a repository owner to review and approve publication. No database changes or user data changes were made.
