"""Validate a manually curated Udyam Times market snapshot without network access."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import math
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "frontend" / "assets" / "udyam-times-market.json"
ALLOWED_HOSTS = {"pib.gov.in", "www.pib.gov.in", "data.gov.in", "www.data.gov.in", "enam.gov.in", "www.enam.gov.in", "api.imd.gov.in", "www.nddb.coop", "www.dahd.gov.in", "dahd.gov.in", "beta.nddb.coop", "cmhelpline.mp.gov.in", "nfdp.dof.gov.in"}


def is_stale(timestamp: str, *, now: datetime, max_age: timedelta) -> bool:
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError):
        return True
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return now - parsed.astimezone(timezone.utc) > max_age


def validate(data: dict) -> None:
    if data.get("schema_version") != 1:
        raise ValueError("unsupported schema_version")
    updated = data.get("last_successful_update")
    if not isinstance(updated, str):
        raise ValueError("last_successful_update must be an ISO timestamp")
    datetime.fromisoformat(updated.replace("Z", "+00:00"))
    market = data.get("market_prices")
    if not isinstance(market, dict) or not isinstance(market.get("records"), list):
        raise ValueError("market_prices.records must be an array")
    seen_market: set[tuple] = set()
    for row in market["records"]:
        for key in ("commodity", "state", "district", "market", "unit", "observation_date", "source_id", "source_url"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"market record missing {key}")
        for key in ("minimum_price", "maximum_price", "modal_price"):
            if isinstance(row.get(key), bool) or not isinstance(row.get(key), (int, float)) or not math.isfinite(row[key]) or row[key] <= 0:
                raise ValueError(f"invalid {key}")
        if not row["minimum_price"] <= row["modal_price"] <= row["maximum_price"]:
            raise ValueError("market price ordering must be minimum <= modal <= maximum")
        date.fromisoformat(row["observation_date"])
        _check_url(row["source_url"])
        key = tuple(str(row.get(k, "")).casefold() for k in ("commodity", "variety", "grade", "state", "district", "market", "observation_date"))
        if key in seen_market:
            raise ValueError("duplicate market observation")
        seen_market.add(key)
    msp = data.get("msp")
    if not isinstance(msp, dict) or not isinstance(msp.get("records"), list):
        raise ValueError("msp.records must be an array")
    seen_msp: set[tuple] = set()
    for row in msp["records"]:
        for key in ("crop", "season", "marketing_year", "source_id", "source_url"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"MSP record missing {key}")
        if row["season"] not in {"Kharif", "Rabi"}:
            raise ValueError("invalid MSP season")
        value = row.get("price_rupees_per_quintal")
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("MSP must be a positive integer rupees/quintal")
        date.fromisoformat(row["announcement_date"])
        _check_url(row["source_url"])
        key = (row["crop"].casefold(), row["season"], row["marketing_year"])
        if key in seen_msp:
            raise ValueError("duplicate MSP crop/year")
        seen_msp.add(key)
    for kind in ("weather", "dairy_livestock"):
        section = data.get(kind)
        if not isinstance(section, dict) or not isinstance(section.get("records"), list):
            raise ValueError(f"{kind}.records must be an array")

    weather = data["weather"]["records"]
    locations = set()
    for row in weather:
        name = row.get("location")
        if not isinstance(name, str) or not name or name in locations:
            raise ValueError("invalid or duplicate weather location")
        locations.add(name)
        if not (20 <= row["latitude"] <= 27 and 74 <= row["longitude"] <= 84):
            raise ValueError("invalid weather coordinates")
        if row.get("source_url") != "https://open-meteo.com/en/docs" or row.get("timezone") != "Asia/Kolkata":
            raise ValueError("invalid weather source or timezone")
        datetime.fromisoformat(row["fetched_at"].replace("Z", "+00:00"))
        current = row["current"]
        datetime.fromisoformat(current["time"])
        for key in ("temperature_2m", "relative_humidity_2m", "weather_code", "wind_speed_10m"):
            if isinstance(current.get(key), bool) or not isinstance(current.get(key), (int, float)) or not math.isfinite(current[key]):
                raise ValueError("invalid current weather")
        if not 0 <= current["relative_humidity_2m"] <= 100 or current["wind_speed_10m"] < 0:
            raise ValueError("invalid weather units")
        days = row.get("days", [])
        if len(days) != 7 or len({d["time"] for d in days}) != 7:
            raise ValueError("incomplete forecast")
        for day in days:
            date.fromisoformat(day["time"])
            for key in ("temperature_2m_min", "temperature_2m_max", "precipitation_sum", "wind_speed_10m_max", "weather_code"):
                if isinstance(day.get(key), bool) or not isinstance(day.get(key), (int, float)) or not math.isfinite(day[key]):
                    raise ValueError("invalid daily weather")
            probability = day.get("precipitation_probability_max")
            if probability is not None and not 0 <= probability <= 100:
                raise ValueError("invalid rain probability")
            if day["temperature_2m_min"] > day["temperature_2m_max"] or day["precipitation_sum"] < 0 or day["wind_speed_10m_max"] < 0:
                raise ValueError("invalid forecast values")
    for row in data["dairy_livestock"]["records"]:
        _check_url(row["source_url"])
        if row.get("kind") != "historical_average" or row.get("unit") != "INR/kg" or not isinstance(row.get("price"), (int, float)) or not math.isfinite(row["price"]) or row["price"] <= 0:
            raise ValueError("invalid historical milk observation")
        if not row.get("reporting_period") or not row.get("geography"):
            raise ValueError("missing milk reporting context")
    fish = data.get("fisheries")
    if not isinstance(fish, dict) or not isinstance(fish.get("records"), list):
        raise ValueError("fisheries.records must be an array")
    for row in [*data["dairy_livestock"].get("advisories", []), *fish["records"]]:
        _check_url(row["url"])
        if row.get("date"):
            date.fromisoformat(row["date"])
        if len(row.get("titles", [])) != 4 or len(row.get("summaries", [])) != 4:
            raise ValueError("missing advisory language fields")


def _check_url(value: str) -> None:
    parts = urlsplit(value)
    if parts.scheme != "https" or parts.hostname not in ALLOWED_HOSTS or parts.username or parts.password or parts.port not in (None, 443):
        raise ValueError("source URL must be HTTPS on an approved official host")


def main() -> int:
    try:
        data = json.loads(SNAPSHOT.read_text(encoding="utf-8-sig"))
        validate(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Market snapshot validation failed: {exc}")
        return 1
    print(f"Market snapshot valid: {len(data['market_prices']['records'])} mandi observations, {len(data['msp']['records'])} MSP rows; no external fetch performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

