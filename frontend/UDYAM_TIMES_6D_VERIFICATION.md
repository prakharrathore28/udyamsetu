# Udyam Times Module 6D verification

Review date 15 December 2026, IST.

## Local operation

The running port 3001 server returned 404 for `/frontend/udyam-times-agri.js`. The
current server source includes the route. The previous rendering path called the
missing module and caught the resulting exception as a snapshot fetch failure.
Restart only the confirmed Udyam Setu frontend in its own terminal with Ctrl+C:

```powershell
Set-Location C:\Users\LENOVO\Documents\UdyamSetu
.\backend\.venv\Scripts\python.exe .\frontend\serve_frontend.py --port 3001
```

The backend on 8001 need not be restarted for these changes. Hard-refresh the
browser after restarting. The browser verification used a fresh, separately
started production-like frontend and read-only proxy to the existing backend.
The original port 3001 process was not terminated.

## Data and source review

* [AGMARKNET / OGD catalog](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi)
  identifies DMI as provider and NDSAP as the release policy. The official
  [resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi)
  and [variety resource](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity)
  pages were accessible. The documented
  [API page](https://data.gov.in/apis/9ef84268-d588-465a-a308-a864a43d0070)
  says the API does not exist. A direct unauthenticated request returned HTTP 400.
  The [official XML archive](https://www.data.gov.in/files/ogd20/ogdpv2dms/s3fs-public/Date-Wise-Prices-all-Commodity.xml)
  was fetched and validated in a temporary copy. It yielded the same 110 MP
  observations, all dated 18 October 2023. Indore 24, Dewas 14, Bhopal 3;
  no Ujjain, Dhar or Sehore rows were present in that snapshot. These are
  historical observations, not current prices.
* [Government Open Data License](https://data.gov.in/Godl) requires provider,
  resource and license attribution for covered datasets. Confirm the license
  on each resource before importing. The archive is not proof of a live feed.
  Sign in or register at data.gov.in, open the resource's API details and use
  Generate API Key only if the API is available. For this unavailable resource,
  use Request API or contact the catalog's data officer. Keep any key outside
  source control and the browser. No API key was supplied or tested.
* [AGMARKNET](https://agmarknet.gov.in/) returned a small HTML page. The
  [e-NAM](https://www.enam.gov.in/) request failed certificate verification in
  this environment. No scraping or TLS bypass was used.
* The snapshot contains 23 MSP announcements, 17 Kharif and 6 Rabi, with
  original PIB links and announcement dates. MSP is distinct from market
  observations and does not guarantee procurement. It also contains seven
  PIB articles across two editions and 18 registry entries.
* [Open-Meteo](https://open-meteo.com/en/docs) returned seven-day forecasts for
  all six city-centre locations. Forecast times and fetch timestamps are shown
  separately. These are model forecasts, not IMD warnings. The free API is
  restricted to non-commercial use; the data license requires attribution.
  Review [terms and pricing](https://open-meteo.com/en/pricing) and
  [license](https://open-meteo.com/en/license). The project is described as
  academic, but the operator must confirm eligibility before enabling
  scheduled use. No commercial subscription was used.
* [IMD API reference](https://api.imd.gov.in/public/api_reference.html)
  documents forecast and warning services. Access authorization and reuse
  conditions for the intended deployment remain unconfirmed. Keep official
  warnings separate from Open-Meteo.
* [Sanchi purchase rates](https://www.sanchidairy.com/milk_purchase_rate.aspx)
  shows a page last-updated date of 24 August 2023. Its table distinguishes
  unions, cow/buffalo, fat and SNF. Effective dates and republication rights
  were not confirmed, so the application links to it without copying rates.
  The existing historical NDDB average is for Varanasi, Uttar Pradesh,
  2023–24, and is not an MP procurement rate.
* [DAHD livestock health resources](https://www.dahd.gov.in/offerings/schemes-and-services/details/livestock-health-disease-control-program-lhdcp-MzN5UTMtQWa)
  and [Department of Fisheries](https://www.dof.gov.in/) provide official
  reference information. The snapshot retains two livestock advisories and
  two fisheries entries, one without a publication date. Verify rights and
  dates before adding further content.

## Manual updates

```powershell
python .\frontend\scripts\validate_udyam_times_market.py
python .\frontend\scripts\activate_udyam_times_market.py --fetch-official-archive
# Only after confirming non-commercial eligibility
python .\frontend\scripts\activate_udyam_times_market.py --fetch-weather --confirm-noncommercial
# Only for an authorized official CSV with INR/quintal prices
python .\frontend\scripts\activate_udyam_times_market.py --import-csv C:\path\official.csv --confirm-official-csv --source-url https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi
```

CSV requires State, District, Market, Commodity, Variety, Grade, Arrival_Date,
Min_Price, Max_Price and Modal_Price columns. Check the source and units first.
Validation rejects invalid prices, dates and duplicates. Updates use atomic
replacement; a failed fetch preserves the existing snapshot.

## Scheduled weather

The existing news workflow can refresh forecasts only when the repository
variable `UDYAM_OPEN_METEO_NONCOMMERCIAL` is set to `true` after the operator
confirms eligibility. It is disabled by default. A separate validated artifact
retains the previous forecast on failure and is bound to the checked-in market
snapshot hash. It does not deploy or commit data. Review and publish the artifact
separately. GitHub artifact retention is 30 days. A changed baseline takes
precedence. No GitHub workflow run was performed in this verification.

For current mandi prices, obtain an authorized current official CSV or request
an available API from the data officer. For Sanchi data, obtain republication
permission and effective dates. For IMD warnings, obtain approved access and
reuse terms. Do not infer or manufacture missing values.
