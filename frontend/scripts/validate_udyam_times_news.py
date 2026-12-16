"""Validate the public Udyam Times news snapshot without fetching or writing data."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "frontend/assets/udyam-times.json"
REGISTRY = ROOT / "frontend/assets/udyam-times-sources.json"
from udyam_times_news_policy import SECTORS
CATEGORIES = set(SECTORS)
HOSTS = {"pib.gov.in", "www.pib.gov.in"}
SOURCES = {"pib-delhi", "pib-bhopal", "pib-national", "pib-mumbai", "rbi", "pib-index"}


def timestamp(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except ValueError:
        return False


def source_url(value):
    if not isinstance(value, str):
        return False
    try:
        u = urlsplit(value)
        return (u.scheme == "https" and (u.hostname in HOSTS or (u.hostname in {"rbi.org.in", "www.rbi.org.in"}
                and u.path.lower() == "/scripts/bs_pressreleasedisplay.aspx" and any(k.lower() == "prid" and v.isdigit() for k,v in parse_qsl(u.query))))
                and not u.username and not u.password and u.port in (None, 443) and bool(u.path))
    except ValueError:
        return False


def article_key(url):
    # PIB uses several official page formats for the same release ID.
    try:
        parts = urlsplit(url)
        prid = next((v for k, v in parse_qsl(parts.query) if k.casefold() == "prid" and v.isdigit()), None)
        host = (parts.hostname or "").lower()
        return ("rbi:" if host in {"rbi.org.in", "www.rbi.org.in"} else "pib:") + prid if source_url(url) and prid else url
    except (ValueError, TypeError):
        return url


def plain(value, limit):
    return (isinstance(value, str) and 0 < len(value) <= limit
            and not any(ord(c) < 32 for c in value) and "<" not in value and ">" not in value)


def validate(snapshot):
    errors = []
    if not isinstance(snapshot, dict) or snapshot.get("schema_version") != 1:
        return ["invalid schema version"]
    if snapshot.get("status") not in ("ok", "partial", "stale", "empty", "unavailable", "awaiting_source_approval"):
        errors.append("invalid snapshot status")
    if snapshot.get("update_mode", "manual") not in ("manual", "github_actions"):
        errors.append("invalid update mode")
    for key in ("last_successful_update", "last_attempted_at"):
        if snapshot.get(key) is not None and not timestamp(snapshot[key]):
            errors.append("invalid " + key)
    articles = snapshot.get("articles")
    if not isinstance(articles, list) or len(articles) > 500:
        return errors + ["invalid article list"]
    seen = set()
    seen_urls = set()
    for i, a in enumerate(articles):
        if not isinstance(a, dict):
            errors.append(f"article {i}: invalid record")
            continue
        url = a.get("source_url")
        expected = hashlib.sha256(url.encode()).hexdigest()[:24] if source_url(url) else None
        ident = a.get("id")
        if not expected or ident != expected or ident in seen:
            errors.append(f"article {i}: invalid or duplicate identifier")
        if isinstance(ident, str):
            seen.add(ident)
        if source_url(url):
            is_rbi = urlsplit(url).hostname in {"rbi.org.in", "www.rbi.org.in"}
            if is_rbi != (a.get("source_id") == "rbi"):
                errors.append(f"article {i}: source host mismatch")
            key = article_key(url)
            if key in seen_urls:
                errors.append(f"article {i}: duplicate release")
            seen_urls.add(key)
        if (not isinstance(a.get("source_id"), str) or a["source_id"] not in SOURCES
                or not isinstance(a.get("category"), str) or a["category"] not in CATEGORIES
                or not plain(a.get("title"), 500)
                or ("summary" in a and not plain(a["summary"], 600))
                or not timestamp(a.get("feed_observed_at"))):
            errors.append(f"article {i}: invalid metadata")
        published = a.get("published_at")
        if ((published is None and a.get("publication_date_status") != "not_provided_in_feed")
                or (published is not None and (not timestamp(published)
                    or a.get("publication_date_status") not in ("provided_in_feed", "provided_by_publisher")))):
            errors.append(f"article {i}: invalid publication date")
        if a.get("verified_status") != "official_source_release" or a.get("measure_status") != "not_assessed_from_feed":
            errors.append(f"article {i}: invalid verification status")
    checks = snapshot.get("source_checks", {})
    if not isinstance(checks, dict):
        errors.append("invalid source checks")
    else:
        for key, check in checks.items():
            if not isinstance(check, dict) or any(
                    check.get(field) is not None and not timestamp(check[field])
                    for field in ("checked_at", "last_successful_at")):
                errors.append("invalid source check")
    editions = snapshot.get("editions", [])
    if not isinstance(editions, list) or len(editions) > 120:
        errors.append("invalid edition archive")
    else:
        for edition in editions:
            if (not isinstance(edition, dict) or not isinstance(edition.get("date"), str)
                    or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", edition["date"])
                    or not isinstance(edition.get("article_ids"), list)
                    or any(not isinstance(i, str) or i not in seen for i in edition["article_ids"])):
                errors.append("invalid edition references")
    slots = snapshot.get("publication_editions", [])
    if not isinstance(slots, list) or len(slots) > 120:
        errors.append("invalid scheduled editions")
    else:
        slot_ids = set()
        for slot in slots:
            if (not isinstance(slot, dict) or not isinstance(slot.get("id"), str)
                    or not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(morning|evening)", slot["id"])
                    or slot["id"] in slot_ids or slot.get("kind") not in ("morning", "evening") or slot.get("review_status") not in ("candidate", "reviewed")
                    or not timestamp(slot.get("scheduled_at")) or not timestamp(slot.get("generated_at"))
                    or not isinstance(slot.get("article_ids"), list)
                    or any(i not in seen for i in slot["article_ids"])):
                errors.append("invalid scheduled edition references")
            else:
                slot_ids.add(slot["id"])
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot", nargs="?", type=Path, default=DEFAULT)
    args = parser.parse_args()
    try:
        errors = validate(json.loads(args.snapshot.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, TypeError):
        errors = ["unreadable snapshot"]
    if errors:
        raise SystemExit("\n".join(errors))
    print("Udyam Times news snapshot valid")


if __name__ == "__main__":
    main()
