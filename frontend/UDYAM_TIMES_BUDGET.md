# Udyam Times budget editions

The budget snapshot is separate from news and market observations. The Union edition links the Ministry of Finance speech and Expenditure Statement 3. Displayed figures and announcement summaries are independently corroborated by attributed PIB releases, whose [copyright policy](https://www.pib.gov.in/content/3604_2_CopyrightPolicy.aspx?lang=1&reg=6) permits accurate reproduction with attribution, subject to third-party exclusions. The [India Budget policy](https://www.indiabudget.gov.in/website-policies.php) requires permission for reproduction, so the portal documents are linked only. Historical figures are independently sourced from PIB releases. Announcement status is shown as of the budget presentation date and may have changed. Figures are departmental totals in crore rupees. They are not grants to individual applicants.

The Madhya Pradesh edition contains document links and presentation metadata only. The [Finance Department copyright policy](https://finance.mp.gov.in/copyright-policy) requires permission for reproduction. Obtain written permission before publishing source content or figures from that portal. Third-party content needs separate clearance.

## Manual update

1. Open the official speech, expenditure statement and source policy. Confirm the financial year, presentation date, units and document version.
2. Record the source URL, review date and exact table row or speech paragraph. Summarise announcements in original words. Keep proposed, approved, notified and operational status separate. Require a dated official notification or other evidence for each status beyond proposed.
3. Add a new edition to `frontend/assets/udyam-times-budget.json`. Keep estimates of different types separate. Compare only the same department, coverage, unit and estimate type in consecutive years. Leave missing values absent.
4. Check related business and scheme slugs against the existing catalog. Links are topical and do not establish eligibility.
5. Run `backend\.venv\Scripts\python.exe frontend\scripts\validate_udyam_times_budget.py` from the project root, then run the frontend tests and rebuild local CSS with `npm run build:css`.
6. Review the rendered edition on desktop and mobile. Publish the snapshot manually after review. No scheduled job or external fetch is enabled.
