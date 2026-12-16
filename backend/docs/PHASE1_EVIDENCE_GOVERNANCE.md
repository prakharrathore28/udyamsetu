# Phase 1 evidence and estimate governance

## Business catalog and financial estimates

The existing catalog investment and monthly ranges are indicative seeded values. The catalog does not record their source, sample geography, or estimation method, so the API and frontend label them as unverified estimates. They are not local forecasts. Calculator formulas and calculator endpoints are unchanged.

Do not add a village or district population, demand, competitor count, or price observation unless the record includes geographic coverage, a named source and URL, reference/collection dates, verification state, unit, and methodology. Store aggregate counts rather than personal or business-owner data. Mark records `verified` only after a reviewer has checked the cited source; otherwise keep them `unverified`. No market evidence records are included by this change, so the correct result remains “unavailable.”

## Government scheme eligibility and freshness

Eligibility rules are evaluated only when they have an HTTPS source on the same host as the scheme's official source and a valid verification date. Missing inputs and unsupported or incomplete rules return `UNKNOWN`. A contradictory source-backed condition may return `FAIL`. A `PASS` is an informational rules check only; it never changes `eligibility_confirmed`, which remains false, and is not an authority decision.

The Stand-Up India rule subset is attributed to the Press Information Bureau release dated 2026-11-11. It checks the beneficiary group, greenfield status, sector, loan range, and the loan limit of 85% of project cost. Its rules-completeness flag remains false because the release is not a complete operational checklist. Do not infer age, income, state, ownership-share, collateral, borrower contribution, or document conditions unless separately verified against current applicable guidance. Other schemes have no structured rules and therefore remain `UNKNOWN`.

The 180-day scheme review interval is an internal review reminder, not a government expiry date. A stale warning does not rewrite the stored `verification_status`; users should confirm current terms through the official source.

For future updates, a reviewer should preserve the official source and date in each rule, update only the specific scheme through a reviewed migration, and set `eligibility_rules_complete=true` only after the complete applicable criteria and document checklist have been checked. Do not use the seed script to overwrite live scheme records as an update mechanism.

## Gemini observability and safe failures

Gemini request telemetry records process-local aggregate counts and duration totals by a bounded success/failure category. Each request also produces a structured log event with outcome, safe category, HTTP status when known, configured model identifier, and duration. The API key, request headers, prompts, response text, and upstream error bodies are excluded. Counters reset when the backend process restarts and are not exposed as a public API; use centralized log collection for durable monitoring.

Generation is not automatically replayed after ambiguous provider 5xx responses. The existing one-time, short `Retry-After` handling for 429 remains bounded. Browser/backend timeouts remain separate from provider outcomes, and no canned response is substituted.
