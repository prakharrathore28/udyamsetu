import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from frontend.scripts import activate_udyam_times_market as ingest
from frontend.scripts import validate_udyam_times_market as validator

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "frontend/assets/udyam-times-market.json"


def test_normalization_and_deduplication():
    row = dict(State="Madhya Pradesh", District="Indore", Market="Indore",
               Commodity="Wheat", Variety="Local", Grade="FAQ",
               Arrival_Date="18/10/2023", Min_Price="2000",
               Max_Price="2400", Modal_Price="2200")
    records = ingest.market_rows([row, row, dict(row, Variety="Other")], ingest.CATALOG, ingest.timestamp())
    assert len(records) == 2
    assert records[0]["observation_date"] == "2023-10-18"
    assert records[0]["unit"] == "INR/quintal"
    for bad in (dict(row, Modal_Price="NaN"), dict(row, Min_Price="3000"),
                dict(row, Commodity="<script>"), dict(row, State="Other"),
                dict(row, Arrival_Date="not-a-date")):
        assert ingest.normalize(bad, ingest.CATALOG, ingest.timestamp()) is None


def test_external_fetch_rejects_unapproved_hosts_and_xml_entities():
    with pytest.raises(ValueError, match="Unapproved"):
        ingest.fetch("https://localhost/private", 100)
    with pytest.raises(ValueError, match="XML"):
        list(ingest.xml_rows(b'<!DOCTYPE x [<!ENTITY a "x">]><x>&a;</x>'))


def test_failed_import_preserves_snapshot(tmp_path, monkeypatch):
    target = tmp_path / "snapshot.json"
    original = SNAPSHOT.read_bytes()
    target.write_bytes(original)
    monkeypatch.setattr(ingest, "SNAPSHOT", target)
    monkeypatch.setattr(ingest, "fetch", lambda *_: b"<root/>")
    monkeypatch.setattr(sys, "argv", ["ingest", "--fetch-official-archive"])
    with pytest.raises(ValueError, match="preserved"):
        ingest.main()
    assert target.read_bytes() == original


def test_manual_csv_requires_source_and_preserves_existing_rows(tmp_path, monkeypatch):
    import csv
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8-sig"))
    target = tmp_path / "snapshot.json"
    target.write_text(json.dumps(data), encoding="utf-8")
    row = data["market_prices"]["records"][0]
    csv_path = tmp_path / "official.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["State", "District", "Market", "Commodity", "Variety", "Grade",
                                               "Arrival_Date", "Min_Price", "Max_Price", "Modal_Price"])
        writer.writeheader()
        writer.writerow(dict(State=row["state"], District=row["district"], Market=row["market"],
                             Commodity=row["commodity"], Variety=row["variety"], Grade=row["grade"],
                             Arrival_Date=row["observation_date"], Min_Price=row["minimum_price"],
                             Max_Price=row["maximum_price"], Modal_Price=row["modal_price"]))
    monkeypatch.setattr(ingest, "SNAPSHOT", target)
    args = ["ingest", "--import-csv", str(csv_path), "--confirm-official-csv"]
    monkeypatch.setattr(sys, "argv", args)
    with pytest.raises(SystemExit):
        ingest.main()
    monkeypatch.setattr(sys, "argv", args + ["--source-url", ingest.CATALOG])
    ingest.main()
    result = json.loads(target.read_text(encoding="utf-8"))
    assert len(result["market_prices"]["records"]) == len(data["market_prices"]["records"])


def test_weather_and_advisory_validation_rejects_invalid_data():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8-sig"))
    broken = deepcopy(data)
    broken["weather"]["records"][0]["days"][0]["precipitation_probability_max"] = 101
    with pytest.raises(ValueError, match="probability"):
        validator.validate(broken)
    broken = deepcopy(data)
    broken["fisheries"]["records"][0]["url"] = "https://example.com/"
    with pytest.raises(ValueError, match="approved official host"):
        validator.validate(broken)
