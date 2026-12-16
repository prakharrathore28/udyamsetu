# Udyam Times agricultural data

All data is a manually refreshed same-origin snapshot. The page never contacts
external data services. No scheduled jobs or paid services are enabled.

## Mandi observations

The [OGD catalog](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi)
links to the [official AGMARKNET XML archive](https://www.data.gov.in/files/ogd20/ogdpv2dms/s3fs-public/Date-Wise-Prices-all-Commodity.xml).
It is attributed to the Directorate of Marketing & Inspection under the
[Government Open Data License – India](https://data.gov.in/Godl). The retrieved
archive contains observations dated 18 October 2023. It is historical and does
not establish current market prices. The snapshot includes all valid MP rows,
including Indore, Dewas and Bhopal. It contains no observations for Ujjain,
Dhar or Sehore in that archive.

The [variety-wise dataset](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity)
does not provide a verified current feed in this review. The catalog's API
resource was unavailable without an API key. [AGMARKNET](https://agmarknet.gov.in/)
was reachable but no current downloadable feed was verified. The
[e-NAM](https://www.enam.gov.in/) TLS check failed; no certificate checks were
disabled and no e-NAM data was ingested.

Use a verified official CSV with headers State, District, Market, Commodity,
Variety, Grade, Arrival_Date, Min_Price, Max_Price, Modal_Price. Prices must
be INR per quintal. Confirm the unit and provenance before importing.
The importer rejects malformed, future, nonpositive or inconsistent values,
deduplicates observations and preserves the previous snapshot on failure.

From the project root, using the existing Python environment

```powershell
.\backend\.venv\Scripts\python.exe -m frontend.scripts.activate_udyam_times_market --fetch-official-archive
.\backend\.venv\Scripts\python.exe -m frontend.scripts.activate_udyam_times_market --import-csv C:\path\official.csv --confirm-official-csv --source-url https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi
.\backend\.venv\Scripts\python.exe -m frontend.scripts.validate_udyam_times_market
```

Imports merge observations by location, commodity, variety, grade and date.
Newer observations are retained, with a limit of 5,000 rows. Keep a reviewed
copy of the snapshot before importing. Source URLs and dates remain visible in the UI.

## Weather

[Open-Meteo documentation](https://open-meteo.com/en/docs),
[terms](https://open-meteo.com/en/terms) and
[attribution](https://open-meteo.com/en/license) apply. The free hosted API is
for eligible non-commercial use. Review terms and obtain the appropriate
commercial plan before commercial use. The data is provided under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution links
are shown on the page. The snapshot uses geocoded city centres in MP, not
district-wide observations. Forecasts are model output and do not replace
official IMD warnings or agricultural advisories.

```powershell
.\backend\.venv\Scripts\python.exe -m frontend.scripts.activate_udyam_times_market --fetch-weather --confirm-noncommercial
```

This manually retrieves six city forecasts. The confirmation is required.
No automatic refresh occurs. Forecasts become stale six hours after retrieval.
All requests must succeed before the snapshot is replaced.

## Dairy, livestock and fisheries

The [NDDB 2023–24 annual report, page 67](https://beta.nddb.coop/wp-content/uploads/2025/08/NDDB_AR_2023_24_Eng.pdf#page=67)
provides the Varanasi Milk Union historical average. It is a Uttar Pradesh
reporting-period statistic, with milk type, fat and SNF unspecified. It is
not an MP procurement rate. No verified current Sanchi or local cooperative
procurement price was found. NDDB's report attribution is retained.

The [PIB copyright policy](https://www.pib.gov.in/content/3604_2_CopyrightPolicy.aspx?lang=1&reg=6) permits accurate attributed reuse, excluding third-party material.
The [MP CM Helpline policy](https://cmhelpline.mp.gov.in/allpolicies.aspx) has similar conditions.
NDDB report-wide redistribution permission was not established. Only the attributed factual figure is shown.
The NFDP portal is linked for further information. Its full content is not copied.

Livestock notices link to the official PIB releases on
[fodder](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2332844&lang=1&reg=3)
and [animal disease control](https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=159684&id=159684&lang=2&reg=48).
The short editorial summaries are attributed and translated for the interface.
Fisheries information links to the
[MP CM Helpline scheme entry](https://cmhelpline.mp.gov.in/KnowYourEntitleDetail.aspx?Schemeid=220&pointvalue=2&status=byschemefor)
and [National Fisheries Digital Platform](https://nfdp.dof.gov.in/nfdp/).
These are information resources. Availability and eligibility must be checked
with the relevant authority. No application opening or price is implied.

Review source permissions and effective dates again before adding or refreshing
these manually curated notices. No full articles are copied.
