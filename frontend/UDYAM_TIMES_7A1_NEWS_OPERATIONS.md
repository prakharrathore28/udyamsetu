# Udyam Times news operations — Module 7A.1

## Scope and publication

News uses the existing static JSON snapshot. The workflow is configured for `30 */2 * * *` UTC, every two hours, and supports manual dispatch. It has read-only repository permissions and uploads a validated artifact. It does not push, deploy or publish. GitHub execution and the hosted update pipeline require separate verification and authorization. A local checkout alone cannot activate a remote schedule. Existing optional weather steps remain opt-in.

Run from the project root on Windows

```powershell
.\backend\.venv\Scripts\python.exe .\frontend\scripts\ingest_udyam_times.py --check-only
.\backend\.venv\Scripts\python.exe .\frontend\scripts\validate_udyam_times_news.py
```

For a reviewed local update, first copy the news snapshot to a private staging directory, then run `ingest_udyam_times.py --snapshot <path-to-copy>`. Validate the result with `validate_udyam_times_news.py <path-to-copy>`. Review source attribution, dates, language and the changes before an authorized publication. Keep the previous valid snapshot for recovery. The script never changes market, MSP, weather, budget or database records.

The workflow restores the previous validated artifact only when its baseline hash matches the checked-in snapshot. Artifacts expire after 30 days. Review and retain approved snapshots separately. A failed source retains previously validated articles. Retries are bounded to one transient network/502/503/504 retry with a one-second delay. Rate-limit and other client errors are not retried. Keep manual checks infrequent and obey any new source restrictions.

The retry also respects `Retry-After` up to five seconds. Longer delays leave the source unavailable for that run. To manually review up to five new PIB releases for official language variants, run `review_udyam_times_localization.py --fetch-official --limit 5`. Add `--write` only after reviewing the results. The review follows links to language variants on PIB and preserves previously bound reviews. This step is not automatic and does not call a translation service.

## Dates and coverage

Only a feed-provided publication timestamp can enter the 24-hour or 72-hour front page. Ingestion time is never used as publication time. The RBI RSS omits a timezone; its source-local clock is interpreted as IST and explicitly labelled as an assumption. Confirm this convention with RBI before treating absolute times as independently verified. Undated items remain in a separate archive. Older-than-seven-day items go to the archive; dated items from days four through seven are accessible using the seven-day filter. Archive dates use IST publication days. Source and original links remain visible.

The local check retrieved five relevant dated RBI items and five relevant undated PIB items. The resulting snapshot contains 17 unique articles, including seven previously retained undated PIB items. Three PIB regional feeds returned empty lists. Sector targets depend on source availability. Classification is keyword-based and should be reviewed; geography is assigned only where the title or PIB Bhopal source supports it. No paid translation or Gemini request is made. A manual review found official English and Urdu variants for the five new PIB releases. RBI titles remain English only. Marathi machine translations cover seven earlier headlines. Untranslated headlines show the original with a translation-unavailable label. Translation coverage is incomplete.

## Source review, 16 December 2026 IST

| Source | Access and permission | Ingestion |
| --- | --- | --- |
| [PIB RSS](https://www.pib.gov.in/ViewRss.aspx?lang=1&reg=3), [terms](https://www.pib.gov.in/ContentPage.aspx?lang=2&menuid=19&reg=48) | Official regional RSS. Accurate, prominently attributed reproduction permitted; third-party material excluded. Current items omit publication dates. | Four existing feeds enabled. |
| [RBI RSS](https://rbi.org.in/Scripts/rss.aspx), [copyright](https://rbi.org.in/scripts/Disclaimer.aspx) | Official press-release RSS returned dated entries. Accurate unmodified reproduction with acknowledgment; third-party material excluded. Timezone absent. | Headlines and links enabled, no summaries. |
| [Agriculture](https://agriwelfare.gov.in/), [MSME](https://www.msme.gov.in/), [Finance](https://finmin.gov.in/), [Commerce](https://commerce.gov.in/), [MoFPI](https://mofpi.gov.in/) | Official publication portals. Feed contracts and reuse permissions need individual review. | Disabled. |
| [NABARD](https://www.nabard.org/), [SIDBI](https://www.sidbi.in/en/press-releases), [DGFT](https://www.dgft.gov.in/CP/), [APEDA](https://apeda.gov.in/) | Official information portals. Public pages do not establish feed reuse permission. SIDBI permits accurate attributed reproduction subject to its [copyright policy](https://www.sidbi.in/en/copyright-policy), but a usable feed was not confirmed. | Disabled. |
| [DAHD](https://www.dahd.gov.in/), [NDDB](https://www.nddb.coop/press), [Fisheries](https://dof.gov.in/) | DAHD requires prior permission for reproduction. Other feed/reuse conditions remain unconfirmed. | Disabled. |
| [Startup India](https://www.startupindia.gov.in/), [MNRE](https://mnre.gov.in/), [GST Council](https://gstcouncil.gov.in/), [CBIC](https://www.cbic.gov.in/) | Official portals; GST Council requires permission for reproduction under its [copyright policy](https://gstcouncil.gov.in/en/copyright-policy). No approved machine-readable feed and reuse combination established. | Disabled. |
| [MP Public Relations](https://www.mpinfo.org/), [IMD](https://mausam.imd.gov.in/), [India Budget](https://www.indiabudget.gov.in/) | Official portals or documents. Automated access and redistribution remain subject to source-specific review. | Disabled for news. |

Homepage reachability does not establish RSS availability or permission. Access from the review environment was inconclusive for Finance, NABARD, MoFPI, Fisheries, MNRE, CBIC and MP Public Relations. The audit does not authorize scraping or third-party publishers. Existing budget and agricultural snapshots retain their own dates and policies.

## Superseded by Module 7A.2

For current source permissions, twice-daily schedules, publication review, article counts and commands, see UDYAM_TIMES_7A2_OPERATIONS.md. The previous two-hour schedule and RBI ingestion instructions are no longer current.
