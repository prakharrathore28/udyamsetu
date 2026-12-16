# Udyam Times localization

The news snapshot remains the source of truth. Its titles, source links, dates and
verification fields are never rewritten by localization. The separate
`frontend/assets/udyam-times-localization.json` cache binds each official
headline to its exact original URL and title. Publisher-linked PIB releases
take precedence. A changed release invalidates the cached match.

The local machine translations in this release are assistant-generated and
unreviewed. The interface labels them as machine translations. Editorial
translations are keyed by the exact original text and source language. They
cover the current reviewed impact analysis and Union Budget announcements.
Missing translations show an unavailable state with a View Original control.
No translation service, background job, API key or paid request is enabled.
New articles or changed editorial text need a reviewed cache entry.

To import local translation drafts, provide a JSON array with `source_text`,
`source_language`, `language` and `text` for each draft. The importer accepts
only known source text, supported languages, plain text and unchanged numbers.
It writes drafts as unreviewed machine translations. It cannot verify linguistic
accuracy. Review the content before publication.

```powershell
.\backend\.venv\Scripts\python.exe -m frontend.scripts.import_udyam_times_translations path\to\drafts.json
```

Add `--write` to update the cache atomically after validation.

To manually check official PIB language links from the project root:

```powershell
.\backend\.venv\Scripts\python.exe -m frontend.scripts.review_udyam_times_localization --fetch-official
```

Add `--write` only after reviewing the results. The command makes bounded
public HTTPS requests to validated PIB release pages and retains existing
editorial translations. It does not fetch or translate full articles.
PIB source links and original text are retained.

Any future translation service must be separately approved. Keep credentials
server-side, allow only approved source text, impose request and cost limits,
cache by source-text hash and target language, and retain provenance and review
status. Review financial figures, policy status and language quality before
publishing translations. Never send account data to a translation service.
