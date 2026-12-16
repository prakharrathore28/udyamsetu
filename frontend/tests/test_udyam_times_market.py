import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "frontend" / "scripts" / "validate_udyam_times_market.py"
spec = importlib.util.spec_from_file_location("market_validator", MODULE_PATH)
validator = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(validator)
SNAPSHOT = json.loads((ROOT / "frontend" / "assets" / "udyam-times-market.json").read_text(encoding="utf-8"))


def test_current_market_snapshot_is_valid_and_contains_no_fabricated_observations():
    validator.validate(SNAPSHOT)
    prices = SNAPSHOT["market_prices"]["records"]
    assert prices and all(r["state"] == "Madhya Pradesh" for r in prices)
    assert all(r["source_url"].startswith("https://www.data.gov.in/") for r in prices)
    assert {r["location"] for r in SNAPSHOT["weather"]["records"]} == {"Indore", "Ujjain", "Dewas", "Dhar", "Sehore", "Bhopal"}
    assert all(len(r["days"]) == 7 for r in SNAPSHOT["weather"]["records"])
    assert SNAPSHOT["dairy_livestock"]["records"][0]["kind"] == "historical_average"
    assert SNAPSHOT["dairy_livestock"]["advisories"] and SNAPSHOT["fisheries"]["records"]
    assert len(SNAPSHOT["msp"]["records"]) == 23


def test_market_validator_rejects_bad_price_order_and_duplicate_observation():
    data = json.loads(json.dumps(SNAPSHOT))
    data["market_prices"]["records"] = [{
        "commodity": "Wheat", "state": "Madhya Pradesh", "district": "Indore", "market": "Indore",
        "minimum_price": 2500, "maximum_price": 2400, "modal_price": 2450, "unit": "INR/quintal",
        "observation_date": "2026-12-14", "source_id": "agmarknet-data-gov-in",
        "source_url": "https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi"
    }]
    with pytest.raises(ValueError, match="price ordering"):
        validator.validate(data)
    data["market_prices"]["records"][0].update(minimum_price=2300, maximum_price=2600, modal_price=2450)
    data["market_prices"]["records"].append(dict(data["market_prices"]["records"][0]))
    with pytest.raises(ValueError, match="duplicate market"):
        validator.validate(data)


def test_market_validator_rejects_external_hosts_and_duplicate_msp_rows():
    data = json.loads(json.dumps(SNAPSHOT))
    data["msp"]["records"][0]["source_url"] = "https://example.com/fake"
    with pytest.raises(ValueError, match="approved official host"):
        validator.validate(data)
    data = json.loads(json.dumps(SNAPSHOT))
    data["msp"]["records"].append(dict(data["msp"]["records"][0]))
    with pytest.raises(ValueError, match="duplicate MSP"):
        validator.validate(data)


def test_market_snapshot_stale_data_threshold():
    now = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)
    assert validator.is_stale((now - timedelta(hours=49)).isoformat(), now=now, max_age=timedelta(hours=48))
    assert not validator.is_stale((now - timedelta(hours=47)).isoformat(), now=now, max_age=timedelta(hours=48))
    assert validator.is_stale("not-a-time", now=now, max_age=timedelta(hours=48))
