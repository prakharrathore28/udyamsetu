"""Manual, bounded public-data updates. No background jobs or credentials."""
import argparse
import csv
import json
import math
from datetime import datetime, timezone, date
from pathlib import Path
import time
import urllib.parse
import urllib.request
import unicodedata
import xml.etree.ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SNAPSHOT = ASSETS / "udyam-times-market.json"
ARCHIVE = "https://www.data.gov.in/files/ogd20/ogdpv2dms/s3fs-public/Date-Wise-Prices-all-Commodity.xml"
CATALOG = "https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi"
WEATHER = "https://api.open-meteo.com/v1/forecast"
GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
LOCATIONS = ("Indore", "Ujjain", "Dewas", "Dhar", "Sehore", "Bhopal")
HOSTS = {"www.data.gov.in", "api.open-meteo.com", "geocoding-api.open-meteo.com"}


class RestrictedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlsplit(newurl)
        if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None, 443):
            raise ValueError("Unapproved redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, limit):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None, 443):
        raise ValueError("Unapproved source")
    opener = urllib.request.build_opener(RestrictedRedirect())
    req = urllib.request.Request(url, headers={"User-Agent": "UdyamSetu/1.0 manual-public-data"})
    with opener.open(req, timeout=20) as response:
        content = response.read(limit + 1)
    if len(content) > limit:
        raise ValueError("Source exceeds size limit")
    return content


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def normalize(row, source_url, fetched):
    d = {"".join(c for c in str(k).casefold().replace("_x0020_", "_") if c.isalnum()): str(v or "").strip()
         for k, v in row.items()}
    def val(*keys):
        return next((d[k] for k in keys if d.get(k)), "")
    state = val("state")
    if state.casefold() != "madhya pradesh":
        return None
    observed = val("arrivaldate", "observationdate")
    try:
        day = datetime.strptime(observed, "%d/%m/%Y").date() if "/" in observed else date.fromisoformat(observed)
        prices = [float(val(k).replace(",", "")) for k in ("minprice", "maxprice", "modalprice")]
    except (ValueError, OverflowError):
        return None
    low, high, modal = prices
    if not all(math.isfinite(x) and x > 0 for x in prices) or not low <= modal <= high or day > date.today():
        return None
    fields = {"state": state, "district": val("district"), "market": val("market"),
              "commodity": val("commodity"), "variety": val("variety"), "grade": val("grade")}
    if any(not fields[k] for k in ("district", "market", "commodity")):
        return None
    if any(len(v) > 160 or any(c in v for c in "<>") for v in fields.values()):
        return None
    return {**fields, "minimum_price": low, "maximum_price": high, "modal_price": modal,
            "unit": "INR/quintal", "observation_date": day.isoformat(), "source_id": "agmarknet-data-gov-in",
            "source_url": source_url, "fetched_at": fetched}


def market_rows(rows, source_url, fetched):
    unique = {}
    for row in rows:
        item = normalize(row, source_url, fetched)
        if item:
            key = tuple(str(item[k]).casefold() for k in
                        ("state", "district", "market", "commodity", "variety", "grade", "observation_date"))
            unique.setdefault(key, item)
    return sorted(unique.values(), key=lambda r: (r["observation_date"], r["district"] in LOCATIONS), reverse=True)[:5000]


def xml_rows(raw):
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("XML declarations are not permitted")
    root = ET.fromstring(raw)
    for node in root.iter():
        d = {child.tag.split("}")[-1]: child.text for child in node}
        if "State" in d and "Arrival_Date" in d:
            yield d


def weather_record(location, fetched):
    query = urllib.parse.urlencode({"name": location, "count": 10, "language": "en", "format": "json"})
    results = json.loads(fetch(GEOCODE + "?" + query, 200000)).get("results", [])
    def folded(value):
        return "".join(c for c in unicodedata.normalize("NFKD", value.casefold()) if not unicodedata.combining(c))
    matches = [r for r in results if r.get("country_code") == "IN" and
               r.get("admin1", "").casefold() == "madhya pradesh" and folded(r.get("name", "")) == folded(location)]
    found = max(matches, key=lambda r: r.get("population", 0) or 0, default=None)
    if not found:
        raise ValueError("Location not verified")
    lat, lon = float(found["latitude"]), float(found["longitude"])
    if not (20 <= lat <= 27 and 74 <= lon <= 84):
        raise ValueError("Coordinates outside expected region")
    query = urllib.parse.urlencode({"latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
        "timezone": "Asia/Kolkata", "forecast_days": 7})
    data = json.loads(fetch(WEATHER + "?" + query, 100000))
    current, daily = data["current"], data["daily"]
    keys = ("time", "weather_code", "temperature_2m_max", "temperature_2m_min",
            "precipitation_probability_max", "precipitation_sum", "wind_speed_10m_max")
    if any(len(daily[k]) != 7 for k in keys):
        raise ValueError("Incomplete forecast")
    days = [{k: daily[k][i] for k in keys} for i in range(7)]
    if any(not isinstance(current.get(k), (float, int)) for k in
           ("temperature_2m", "relative_humidity_2m", "weather_code", "wind_speed_10m")):
        raise ValueError("Incomplete current conditions")
    return {"location": location, "state": "Madhya Pradesh", "latitude": lat, "longitude": lon,
            "location_basis": "geocoded city centre", "current": {k: current.get(k) for k in
            ("time", "temperature_2m", "relative_humidity_2m", "weather_code", "wind_speed_10m", "precipitation")},
            "days": days, "timezone": "Asia/Kolkata", "fetched_at": fetched,
            "source_id": "open-meteo", "source_url": "https://open-meteo.com/en/docs"}


def main():
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--fetch-official-archive", action="store_true")
    group.add_argument("--import-csv", type=Path)
    group.add_argument("--fetch-weather", action="store_true")
    p.add_argument("--confirm-official-csv", action="store_true", help="Confirm official provenance and INR/quintal units")
    p.add_argument("--source-url", help="Official data.gov.in resource URL for the imported CSV")
    p.add_argument("--confirm-noncommercial", action="store_true")
    args = p.parse_args()
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8-sig"))
    now = timestamp()
    if args.fetch_weather:
        if not args.confirm_noncommercial:
            p.error("Confirm eligibility for the Open-Meteo non-commercial free API")
        updated = []
        for location in LOCATIONS:
            updated.append(weather_record(location, now))
            time.sleep(1)
        data["weather"] = {"status": "forecast", "records": updated, "source_id": "open-meteo",
                           "last_successful_update": now}
    else:
        if args.fetch_official_archive:
            rows, source = xml_rows(fetch(ARCHIVE, 4000000)), ARCHIVE
        else:
            if not args.confirm_official_csv or not args.import_csv.is_file() or args.import_csv.stat().st_size > 10000000:
                p.error("Provide an official CSV under 10 MB and confirm its provenance")
            if not args.source_url:
                p.error("Provide the official resource URL with --source-url")
            try:
                from .validate_udyam_times_market import _check_url
            except ImportError:
                from validate_udyam_times_market import _check_url
            parsed = urllib.parse.urlsplit(args.source_url)
            if parsed.hostname not in {"data.gov.in", "www.data.gov.in"}:
                p.error("CSV source must be an official data.gov.in resource")
            _check_url(args.source_url)
            rows = csv.DictReader(args.import_csv.open(encoding="utf-8-sig", newline=""))
            source = args.source_url
        records = market_rows(rows, source, now)
        if not records:
            raise ValueError("No valid Madhya Pradesh observations; existing snapshot preserved")
        existing = data.get("market_prices", {}).get("records", [])
        fields = ("state", "district", "market", "commodity", "variety", "grade", "observation_date")
        merged = {tuple(str(r.get(k, "")).casefold() for k in fields): r for r in existing}
        for row in records:
            merged[tuple(str(row.get(k, "")).casefold() for k in fields)] = row
        records = sorted(merged.values(), key=lambda r: r["observation_date"], reverse=True)[:5000]
        data["market_prices"] = {"status": "observed", "records": records, "source_id": "agmarknet-data-gov-in",
                                 "last_successful_update": now}
    data["last_successful_update"] = now
    try:
        from .validate_udyam_times_market import validate
    except ImportError:
        from validate_udyam_times_market import validate
    validate(data)
    tmp = SNAPSHOT.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(SNAPSHOT)
    print("Snapshot updated", "weather locations" if args.fetch_weather else "market observations",
          len(data["weather" if args.fetch_weather else "market_prices"]["records"]))


if __name__ == "__main__":
    main()
