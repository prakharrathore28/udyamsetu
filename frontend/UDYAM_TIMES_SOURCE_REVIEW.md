# Udyam Times — Module 2A source review and manual ingestion

## Approved PIB feeds

PIB's official RSS selector identifies its region codes: `3` Delhi, `38` Bhopal, `48` National, and `1` Mumbai. Each corresponding Press Releases RSS URL is recorded in `assets/udyam-times-sources.json` and allow-listed in the ingestion script. PIB's copyright policy permits reproduction of material featured on PIB without prior approval when it is reproduced accurately and prominently attributed; it excludes third-party material. Accordingly, the app stores only PIB RSS titles, official release links, feed publication dates and short feed summaries when provided, source attribution, and category. It does not fetch release pages or retain article text from them.

Official references:

- PIB RSS listings: <https://www.pib.gov.in/ViewRss.aspx?lang=1&reg=3> (Delhi), <https://www.pib.gov.in/ViewRss.aspx?lang=1&reg=38> (Bhopal), <https://www.pib.gov.in/ViewRss.aspx?lang=1&reg=48> (National), <https://www.pib.gov.in/ViewRss.aspx?lang=1&reg=1> (Mumbai).
- PIB reuse conditions: <https://www.pib.gov.in/content/102_2_Copyright-Policy.aspx?lang=1&reg=17>.

## Feed findings — live check on 2026-12-14

The previous `Regid=1` feed was mistakenly treated as national; PIB identifies it as Mumbai and it returned HTTP 200 with zero items. National (`48`) and Bhopal (`38`) also returned HTTP 200 with zero items. Delhi (`3`) returned HTTP 200 and 20 RSS items. All 20 included a headline and official URL but no publication date or summary; the feed titles were Hindi despite `Lang=1`. The ingestion classifier recognizes relevant Hindi keywords without translating the title. Only items that match a configured business category are retained. The current Delhi feed yielded four relevant headlines (two trade, one agriculture, and one technology); because their RSS entries omit publication dates, the UI states that limitation rather than deriving dates from linked pages. No release-page scraping is performed.

PIB release feeds are general office feeds, not ministry-specific feeds. No separate ministry-scoped RSS feed was located in the reviewed official RSS list. To discover additional official RSS feeds, use PIB's own RSS selector and verify source identity, fields, and applicable copyright terms first.

## Disabled sources

RBI feed access has been observed, but permission to republish/cache its entries remains unconfirmed. India Budget policy requires Ministry of Finance permission to reproduce content, so only official document links are shown. AGMARKNET/e-NAM, Agriculture Ministry, NDDB, DAHD, NABARD, MSME, MoFPI, DGFT, and IMD remain disabled until each access method, rights, and permitted fields are independently verified. No external news summaries, market prices, weather, subsidy amounts, or eligibility claims are fabricated.

## Manual operation

From the project root:

```powershell
backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py --check-only
backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py
```

The command uses only Python's standard library. It fetches only exact approved HTTPS feed URLs, enforces host/redirect allowlists and TLS verification, rejects DTD/entity declarations and non-UTF-8 XML, sanitizes feed summaries, validates official PIB URLs, counts fetched/parsed/relevant/rejected/duplicate entries, deduplicates across feeds, and atomically updates the static JSON snapshot. On source failure, the last successful article snapshot and timestamp are preserved and the source is marked failed/stale. It does not access the database, crawl release pages, run automatically, call Gemini, or schedule GitHub Actions.

RSSHub and Feedparser were not needed for the official RSS sources. Feedparser would add a dependency without solving the missing RSS publication dates; RSSHub is not used as an intermediary.


## Phase 3 Module 3 — Agricultural market intelligence source review

### Data availability and reuse decisions (reviewed 2026-12-14)

- **AGMARKNET / data.gov.in mandi dataset:** The official resource describes daily commodity market minimum, maximum and modal prices. Its API Details page says that an API for this resource does not exist. The catalog is under Government Open Data License (India) when its dataset license metadata marks it shareable/non-sensitive; use requires provider/source/license attribution and has no continuity warranty. Since there is no verified API endpoint or retrieved dataset in this release, ingestion stays disabled and the mandi table intentionally contains zero records. The current UI does not infer prices or call the site.
- **e-NAM:** The official live-price page is linked. No public API contract or reusable metadata terms were confirmed; no scraping or ingestion is enabled.
- **IMD:** The official API reference documents forecasts, warnings, rainfall and agromet advisories. The portal requires registration/access, and applicable reuse/production terms still require confirmation. No account or credential was obtained; no weather observations are published.
- **NDDB:** Its website policy allows accurate reproduction with prominent acknowledgement, but excludes third-party material and cautions against treating site information as legal/professional advice. No structured feed or specific local procurement dataset was verified. The app links to NDDB and does not cache or assert milk prices.
- **DAHD:** Reproduction requires prior permission. No permission was obtained. The app links to the department only and does not reproduce its notices or datasets.
- **MSP:** The snapshot contains 17 Kharif 2026-27 rows and 6 Rabi 2027-28 rows manually transcribed from official PIB tables, each with announcement date, rupees/quintal and a direct PIB release URL. PIB permits accurate reproduction with prominent acknowledgement, excluding third-party material. The interface labels MSP as an announced support price, separate from mandi observations and procurement eligibility. The snapshot is not a live procurement service.

Official references:

- AGMARKNET dataset: https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi
- API details (no API listed for this resource): https://data.gov.in/apis/9ef84268-d588-465a-a308-a864a43d0070
- Government Open Data License (India): https://data.gov.in/Godl
- e-NAM live prices: https://www.enam.gov.in/web/dashboard/live_price
- IMD API reference and portal: https://api.imd.gov.in/public/api_reference.html and https://api.imd.gov.in/public/
- NDDB website policies: https://www.dairyknowledge.in/dkp/article/website-policies
- DAHD website policy: https://www.dahd.gov.in/policies
- Kharif MSP release (announced 2026-05-13): https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260617&lang=1&reg=3
- Rabi MSP release (announced 2026-09-30): https://www.pib.gov.in/PressReleasePage.aspx?PRID=2316956&lang=2&reg=3
- PIB reproduction policy: https://www.pib.gov.in/content/102_2_Copyright-Policy.aspx?lang=1&reg=17

### Snapshot, update and validation

Agricultural market intelligence is kept in `assets/udyam-times-market.json`, separate from the newspaper article snapshot. Market observation dates and source fetch timestamps are distinct fields. This initial snapshot contains **0 mandi observations, 23 MSP rows, 0 weather records and 0 dairy/livestock records**. `last_successful_update` is the timestamp when the static snapshot was source-checked/curated, not a market observation time.

No market/weather/dairy updater is enabled until the official source offers a permitted access method. Manual checks/curation use these commands from the project root:

```powershell
# Validate static market/MSP data, types, official HTTPS hosts, units, dates, ordering and duplicates (offline)
backend\.venv\Scripts\python.exe frontend\scripts\validate_udyam_times_market.py

# Re-fetch only the already-approved PIB article feeds (no market/weather scraping)
backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py --check-only
backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py
```

Once the relevant agency publishes an API and reuse terms/fields have been approved, an authorized operator may manually prepare a replacement snapshot, preserve the previous file, then run the validator. The validator never performs network access and never writes/overwrites the snapshot. On failed external fetches, keep the prior snapshot and label its age; do not replace valid data with empty data.

All dynamic text is rendered through `textContent`; external links require HTTPS, approved government hosts, no URL credentials and use `noopener noreferrer`. Table-only horizontal scrolling is scoped to Udyam Times. No database, migration, external billable API, Gemini, scheduled job or continuous worker is involved.
