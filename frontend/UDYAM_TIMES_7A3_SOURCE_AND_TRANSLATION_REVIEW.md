# Udyam Times 7A.3 Source, Freshness and Translation Review

Review date: 16 December 2026 (IST). This is a local review record, not a public edition or permission from source owners.

## Decisions

No non-PIB source was enabled during this pass. The required bar is both documented reuse permission for the exact intended fields and a normal, authorized access path that works with verified TLS. A permitted source with an inaccessible endpoint remains disabled. Existing PIB sources and the public PIB index remain the only active news ingestion sources. No database or user data was changed.

| Candidate | Access / reuse review | Decision |
| --- | --- | --- |
| PIB | Existing approved feed/index path. PIB policy permits accurate attributed reproduction excluding third-party material. | Enabled; headline/link/date metadata only within the existing adapter limits. |
| SIDBI | Copyright policy permits accurate reproduction without specific permission, with prominent attribution and third-party exclusion. Official press-release HTML returned HTTP 200, but its documented DataTables JSON source returned HTTP 403 in the earlier source check. | Disabled. Do not retry by bypassing the endpoint restriction; ask SIDBI for an authorized feed/API or permission. |
| CBIC Tax Information Portal | Official policy permits accurate attributed reproduction excluding third-party material. Local Python TLS verification failed on the policy host, so an automated access route was not verified. | Disabled until verified TLS and a documented, stable feed/API are available. |
| ICAR | ICAR Research Data Management Policy 2025 allows text/images in media releases for news reporting and publicity, with citation; third-party material is excluded and image-specific copyright/date requirements apply. The general portal copyright policy otherwise requires permission, and a current local TLS probe failed with hostname mismatch. | Disabled until release-only scope and a verified TLS delivery path are confirmed. |
| DAHD / DARE / Fisheries Survey of India | Reviewed policy pages require prior permission; FSI and DARE are also subject to those terms. | Disabled pending written permission for intended metadata and access method. |
| APEDA | Copyright policy requires permission before reproduction; terms also reserve third-party material. | Disabled pending written permission. |
| Madhya Pradesh portals | Reviewed MP service copyright policy requires permission. No general MPInfo/Jansampark content-reuse license was verified. | Disabled pending department-specific permission and stable authorized feed. |
| Startup India | Copyright policy requires proper permission; third-party content excluded. | Disabled pending permission. |
| Ministry of MSME | Site terms were available but no affirmative permission covering proposed metadata republication was verified in this review. | Disabled pending explicit reuse terms or permission. |
| NABARD | No reuse permission for news metadata was established; NABARD portal terms restrict unauthorized reproduction. | Disabled. |
| RBI, GST Council, APEDA, other ministries and candidate sources in the existing registry | Existing registry records remain unchanged and disabled where permission, endpoint access, or TLS has not been confirmed. | Disabled; see the source registry for itemized status. |
| Independent providers | The Conversation grants article republication under CC BY-ND with author/institution attribution, link and per-article page-view counter; translation is a derivative and requires author approval. Its tracker/CSP/privacy implications and exact article-level eligibility have not been accepted for this static integration. Indian Express RSS terms reserve republication to paid/licensed use; AP terms require service licensing. | No independent feed enabled. Reassess only with a compliant source-specific license/access path. |

Official policy references:
- [SIDBI Copyright Policy](https://www.sidbi.in/copyright-policy) and [SIDBI Press Releases](https://www.sidbi.in/en/press-releases).
- [CBIC Tax Information Portal policy](https://taxinformation.cbic.gov.in/websitepolicy).
- [ICAR Research Data Management Policy 2025](https://www.icar.gov.in/sites/default/files/2025-10/ICAR_Research-Data-Management-Policy_2025.pdf#page=32) and [ICAR Copyright Policy](https://www.icar.gov.in/en/node/15449/).
- [DARE Website Policies](https://dare.gov.in/website-policies); [Fisheries Survey of India Copyright Policy](https://fsi.gov.in/copyright-policy).
- [APEDA Copyright Policy](https://apeda.gov.in/sites/default/files/documents/2024-07/Copyright_Policy.pdf#page=1).
- [Startup India Website Policy](https://www.startupindia.gov.in/content/sih/en/website-policy.html).
- [The Conversation republishing terms](https://theconversation.com/us/republishing-guidelines); [Indian Express RSS terms](https://indianexpress.com/rss/).

## Genuine snapshot at review

The checked-in snapshot is timestamped `2026-12-16T05:54:04Z` (11:24 IST) and contains 38 records including five preserved but hidden historical RBI entries. The publishable news set is 33 articles: 21 PIB index releases and 12 PIB Delhi feed entries. No non-PIB article was counted as live. The latest dated item is within the snapshot window, but this cache timestamp is not proof that sources are fresh now.

Primary category counts are publishable total / within 24 hours / within 72 hours from the snapshot timestamp:

| Category | Total / 24h / 72h |
| --- | ---: |
| Agriculture | 7 / 2 / 3 |
| Banking | 4 / 2 / 3 |
| Logistics | 4 / 2 / 3 |
| MSME | 4 / 2 / 3 |
| Regional (not confirmed as Madhya Pradesh) | 2 / 2 / 2 |
| Skills | 3 / 2 / 2 |
| Startups | 2 / 2 / 2 |
| Technology | 2 / 0 / 1 |
| Trade | 5 / 0 / 2 |
| All other categories | 0 |

Dairy/livestock, fisheries/poultry, subsidies/schemes, budgets, tax/GST, rural entrepreneurship, renewable energy, retail, food processing, weather/advisories, and MP-specific reporting do not meet the 3–5 recent stories target. We have not filled them with unrelated headlines.

The market JSON retains historical AGMARKNET observations dated 18 October 2023. The existing renderer derives the stale notice from observation dates; those rows are not current prices. The separate Open-Meteo snapshot was fetched on 15 December 2026 and is a forecast, not an IMD warning; its six-hour stale threshold now marks it stale. No data values were rewritten.

## Translation cache and model availability

Actual matched coverage for the 33 publishable news items is English 32/33, Hindi 29/33, Urdu 29/33 and Marathi 0/33. English/Hindi/Urdu coverage includes the original language or a verified official PIB variant, not a machine translation. Missing translations remain marked unavailable.

AI4Bharat IndicTrans2 documents support for Hindi, Marathi, Urdu and English among its 22 languages and publishes model/code under MIT terms. The model is a local option, but the current project environment has no `torch`, `transformers`, SentencePiece or IndicTrans2 model weights; only the `ctranslate2` runtime package is present. No weights were downloaded and no translation was generated. Model repository: [AI4Bharat IndicTrans2](https://github.com/AI4Bharat/IndicTrans2); license: [MIT](https://github.com/AI4Bharat/IndicTrans2/blob/main/LICENSE).

The existing import cache now accepts exact title/summary strings from new snapshot articles and the viewer can render those cached translations with its existing localized “Machine translation · unreviewed” label. Numeric preservation, text validation and explicit manual `--write` remain in force. This makes the cache reusable without enabling external or automatic billable translation. No model output was added in this pass.

## Schedule and publication controls

`.github/workflows/udyam-times-update.yml` retains exactly `30 1 * * *` and `30 13 * * *` UTC (07:00/19:00 IST) plus `workflow_dispatch`. The job stages a validated artifact; it does not push or publish it. Edition ID derivation, concurrency exclusion, duplicate suppression, prior-snapshot restoration, and validation are handled by existing scripts and regression tests. The workflow does not perform model translation; translations remain official-source-linked or manually imported into the cache.

## Commands and limitations

Run from project root using the existing environment:

```powershell
..\backend\.venv\Scripts\python.exe -m pytest backend/tests frontend/tests
node --test frontend/tests/*.test.cjs
..\backend\.venv\Scripts\python.exe frontend\scripts\ingest_udyam_times.py --check-only
..\backend\.venv\Scripts\python.exe frontend\scripts\validate_udyam_times_news.py
..\backend\.venv\Scripts\python.exe frontend\scripts\validate_udyam_times_market.py
```

No 3–5 stories-per-sector coverage target is met. No new source can be activated until an authorized endpoint is verified; the access and licensing blockers above remain. Marathi news translation remains unimplemented because no local model is available and external translation was not authorized.

