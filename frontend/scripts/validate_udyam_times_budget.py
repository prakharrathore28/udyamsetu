"""Validate the curated budget snapshot without fetching external resources."""
import argparse
import json
import math
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT = Path(__file__).resolve().parents[1] / "assets" / "udyam-times-budget.json"
HOSTS = {"www.indiabudget.gov.in", "www.pib.gov.in", "finance.mp.gov.in"}
SECTORS = {"agriculture", "dairy", "fisheries", "msme", "food", "rural", "credit", "storage", "energy", "infrastructure", "tax", "trade"}

def valid_url(value):
    try:
        u = urlsplit(value)
        return u.scheme == "https" and u.hostname in HOSTS and not u.username and not u.password and u.port in (None, 443)
    except (TypeError, ValueError):
        return False

def valid_year(value):
    return isinstance(value, str) and bool(re.fullmatch(r"\d{4}-\d{2}", value)) and (int(value[:4]) + 1) % 100 == int(value[-2:])

def valid_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False

def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0

def validate(data):
    errors = []
    def check(ok, message):
        if not ok:
            errors.append(message)
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return ["Invalid snapshot schema"]
    check(valid_date(data.get("review_date")), "Invalid review date")
    sources = data.get("sources")
    editions = data.get("editions")
    if not isinstance(sources, list) or not isinstance(editions, list):
        return errors + ["Sources and editions must be lists"]
    ids = {s.get("id") for s in sources if isinstance(s, dict)}
    check(ids == {"union", "mp"} and len(sources) == 2, "Unexpected source registry")
    for s in sources:
        check(isinstance(s, dict) and valid_url(s.get("policy_url")) and bool(s.get("permission")), "Invalid source policy")
    seen = set()
    for e in editions:
        if not isinstance(e, dict):
            errors.append("Invalid edition")
            continue
        key = (e.get("kind"), e.get("state"), e.get("year"))
        check(key not in seen, "Duplicate edition")
        seen.add(key)
        check(valid_year(e.get("year")) and valid_date(e.get("publication_date")), "Invalid edition dates")
        check(e.get("source_id") in ids, "Unknown source")
        check(e.get("kind") in {"union", "state"} and e.get("status") in {"reviewed", "historical_estimates", "metadata_only"}, "Invalid edition status")
        if e.get("kind") == "state":
            check(e.get("state") == "Madhya Pradesh" and e.get("source_id") == "mp" and e.get("status") == "metadata_only", "State permission not established")
        else:
            check(e.get("source_id") == "union" and e.get("state") == "", "Invalid Union source")
        for doc in e.get("documents", []):
            check(isinstance(doc, dict) and valid_url(doc.get("url")) and bool(doc.get("label")), "Invalid document")
        allocations = e.get("allocations", [])
        announcements = e.get("announcements", [])
        if not isinstance(allocations, list) or not isinstance(announcements, list):
            errors.append("Invalid edition records")
            continue
        if e.get("status") == "metadata_only":
            check(not allocations and not announcements, "Unapproved state content")
        categories = set()
        for a in allocations:
            if not isinstance(a, dict):
                errors.append("Invalid allocation")
                continue
            check(a.get("sector") in SECTORS and a.get("unit") == "INR_crore" and a.get("estimate") in {"BE", "RE", "Actual"}, "Invalid allocation type or unit")
            check(number(a.get("current")) and valid_url(a.get("source_url")) and bool(a.get("category")), "Invalid allocation value or source")
            check(a.get("category") not in categories, "Duplicate allocation")
            categories.add(a.get("category"))
            if "previous" in a or "previous_year" in a:
                prev, year = a.get("previous_year"), e.get("year")
                check(a.get("previous_estimate") == a.get("estimate") and number(a.get("previous")) and valid_year(prev) and valid_year(year) and int(prev[:4]) + 1 == int(year[:4]), "Incomparable years or values")
        for a in announcements:
            if not isinstance(a, dict):
                errors.append("Invalid announcement")
                continue
            status = a.get("status")
            check(a.get("sector") in SECTORS and status in {"proposed", "approved", "notified", "operational"} and valid_url(a.get("source_url")) and bool(a.get("title")) and bool(a.get("summary")), "Invalid announcement")
            if status != "proposed":
                evidence = a.get("status_evidence") or {}
                check(isinstance(evidence, dict) and valid_url(evidence.get("url")) and bool(evidence.get("reference")), "Missing policy status evidence")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=DEFAULT)
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text(encoding="utf-8-sig"))
    errors = validate(data)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Budget snapshot valid:", len(data["editions"]), "editions")

if __name__ == "__main__":
    main()
