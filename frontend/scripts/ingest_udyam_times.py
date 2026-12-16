"""Manually update the Udyam Times static snapshot from approved official PIB sources.

Reads approved official PIB feed and release-index metadata. Disabled sources are not fetched. No database or third-party pages are accessed.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import ssl
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener
import time
from udyam_times_news_policy import IST, category_for, geography, similar_title
from pib_index_news import INDEX_URL, DETAIL_PREFIX, ingest_index
from udyam_times_editions import record_edition
import xml.etree.ElementTree as ET

# The validator is shared with the workflow and runs before any snapshot replacement.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_udyam_times_news import article_key, validate as validate_news_snapshot


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_PATH = ROOT / "frontend" / "assets" / "udyam-times.json"
REGISTRY_PATH = ROOT / "frontend" / "assets" / "udyam-times-sources.json"
SOURCE_FEEDS = {
    "pib-delhi": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
    "pib-bhopal": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=38",
    "pib-national": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=48",
    "pib-mumbai": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=1",
    "rbi": "https://rbi.org.in/pressreleases_rss.xml",
}
ALLOWED_HOSTS = {"pib.gov.in", "www.pib.gov.in", "rbi.org.in", "www.rbi.org.in"}
MAX_FEED_BYTES = 2_000_000
MAX_ENTRIES = 100
MAX_TITLE = 500
MAX_SUMMARY = 600
USER_AGENT = "UdyamTimes/1.0 (+manual official-source ingestion)"
INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30))


class FeedError(Exception):
    """A sanitized source fetch or feed validation failure."""

    def __init__(self, category: str, retry_after: float | None = None):
        super().__init__(category)
        self.category = category
        self.retry_after = retry_after


class PlainText(HTMLParser):
    """Drop markup and active content from publisher-provided RSS descriptions."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "iframe", "object", "svg", "math"}:
            self.skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "iframe", "object", "svg", "math"} and self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def text_of(element: ET.Element | None) -> str:
    if element is None:
        return ""
    return " ".join(part.strip() for part in element.itertext() if part and part.strip())


def clean_summary(value: str) -> str:
    parser = PlainText()
    parser.feed(value[:20_000])
    parser.close()
    cleaned = re.sub(r"\s+", " ", html.unescape(" ".join(parser.parts))).strip()
    return cleaned[:MAX_SUMMARY].rstrip()


def approved_article_url(value: str, source_id: str = "pib-delhi") -> str | None:
    try:
        parts = urlsplit(value.strip())
        port = parts.port
    except ValueError:
        return None
    if (
        parts.scheme.lower() != "https"
        or (parts.hostname or "").lower() not in ({"rbi.org.in", "www.rbi.org.in"} if source_id == "rbi" else {"pib.gov.in", "www.pib.gov.in"})
        or (source_id == "rbi" and (parts.path.lower() != "/scripts/bs_pressreleasedisplay.aspx" or not re.fullmatch(r"prid=\d+", parts.query, re.I)))
        or parts.username
        or parts.password
        or port not in (None, 443)
        or not parts.path
    ):
        return None
    return urlunsplit(("https", (parts.hostname or "").lower(), parts.path, parts.query, ""))


def normalized_date(value: str, source_id: str = "") -> str | None:
    if not value.strip():
        return None
    try:
        parsed = parsedate_to_datetime(value.strip())
    except (TypeError, ValueError, OverflowError):
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        if source_id != "rbi":
            return None
        # RBI RSS supplies local times without an offset. Display this assumption.
        parsed = parsed.replace(tzinfo=IST)
    return parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _child(item: ET.Element, name: str) -> ET.Element | None:
    return next((element for element in item if local_name(element.tag) == name), None)


def _child_text(item: ET.Element, *names: str) -> str:
    for name in names:
        value = text_of(_child(item, name))
        if value:
            return value
    return ""


def item_link(item: ET.Element, is_atom: bool) -> str:
    link = _child(item, "link")
    if link is None:
        return ""
    if is_atom:
        links = [element for element in item if local_name(element.tag) == "link"]
        link = next((entry for entry in links if entry.get("rel", "alternate") == "alternate"), links[0] if links else None)
        return (link.get("href", "") if link is not None else "").strip()
    return text_of(link)


def parse_feed_report(payload: bytes, fetched_at: str, source_id: str) -> tuple[list[dict], dict[str, int]]:
    if len(payload) > MAX_FEED_BYTES:
        raise FeedError("invalid_or_oversized_feed")
    try:
        # Restrict feeds to UTF-8 before checking declarations, preventing
        # UTF-16 encodings from bypassing the DTD/entity rejection.
        xml_text = payload.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise FeedError("invalid_feed_encoding") from exc
    if "<!DOCTYPE" in xml_text.upper() or "<!ENTITY" in xml_text.upper():
        raise FeedError("invalid_or_oversized_feed")
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise FeedError("invalid_feed_xml") from exc
    root_type = local_name(root.tag)
    if root_type == "rss":
        entries = [element for element in root.iter() if local_name(element.tag) == "item"]
        is_atom = False
    elif root_type == "feed":
        entries = [element for element in root if local_name(element.tag) == "entry"]
        is_atom = True
    else:
        raise FeedError("unsupported_feed_format")

    output: dict[str, dict] = {}
    successfully_parsed = 0
    rejected_invalid = 0
    relevant_raw = 0
    rejected_irrelevant = 0
    missing_publication_dates = 0
    for item in entries[:MAX_ENTRIES]:
        raw_title = text_of(_child(item, "title"))
        title = raw_title if source_id == "rbi" else clean_summary(raw_title)[:MAX_TITLE].strip()
        if len(title) > MAX_TITLE or "<" in title or ">" in title:
            title = ""
        source_url = approved_article_url(item_link(item, is_atom), source_id)
        raw_date = _child_text(item, "pubdate", "published")
        published = normalized_date(raw_date, source_id)
        if not title or not source_url:
            rejected_invalid += 1
            continue
        successfully_parsed += 1
        if not published:
            missing_publication_dates += 1
        summary = "" if source_id == "rbi" else clean_summary(_child_text(item, "description", "summary"))
        category = category_for(title, summary)
        if category is None:
            rejected_irrelevant += 1
            continue
        relevant_raw += 1
        article_id = hashlib.sha256(source_url.encode("utf-8")).hexdigest()[:24]
        article = {
            "id": article_id,
            "source_id": source_id,
            "title": title,
            "source_url": source_url,
            "published_at": published,
            "publication_date_status": "provided_in_feed" if published else "not_provided_in_feed",
            "feed_observed_at": fetched_at,
            "category": category,
            "verified_status": "official_source_release",
            "measure_status": "not_assessed_from_feed",
        }
        article["geography"] = geography(title, source_id)
        article["source_language"] = "en" if source_id == "rbi" or not re.search(r"[\u0900-\u097f]", title) else "hi"
        if source_id == "rbi" and published:
            article["publication_timezone_status"] = "source_zone_unspecified_IST_assumed"
        if summary:
            article["summary"] = summary
        # Keep the first occurrence in feed order (normally newest); duplicate
        # copies must not replace its permitted summary with a later variant.
        output.setdefault(article_key(source_url), article)
    stats = {
        "fetched_items": len(entries),
        "successfully_parsed_items": successfully_parsed,
        "relevant_items": relevant_raw,
        "unique_relevant_articles": len(output),
        "rejected_items": max(0, len(entries) - relevant_raw),
        "rejected_invalid_items": rejected_invalid,
        "rejected_irrelevant_items": rejected_irrelevant,
        "duplicate_relevant_items": max(0, relevant_raw - len(output)),
        "missing_publication_dates": missing_publication_dates,
    }
    return sorted(output.values(), key=lambda article: (article.get("published_at") or "", article.get("feed_observed_at", "")), reverse=True), stats


def parse_feed(payload: bytes, fetched_at: str) -> list[dict]:
    """Compatibility helper for focused parser tests."""
    return parse_feed_report(payload, fetched_at, "pib-delhi")[0]


class ApprovedRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            target = urlsplit(newurl)
            port = target.port
        except ValueError as exc:
            raise FeedError("redirect_rejected") from exc
        original_host = (urlsplit(getattr(req, "full_url", "")).hostname or "").lower()
        same_publisher = ((original_host in {"pib.gov.in", "www.pib.gov.in"} and (target.hostname or "").lower() in {"pib.gov.in", "www.pib.gov.in"}) or
                          (original_host in {"rbi.org.in", "www.rbi.org.in"} and (target.hostname or "").lower() in {"rbi.org.in", "www.rbi.org.in"}))
        if (
            not same_publisher or target.scheme.lower() != "https"
            or (target.hostname or "").lower() not in ALLOWED_HOSTS
            or port not in (None, 443)
            or target.username
            or target.password
        ):
            raise FeedError("redirect_rejected")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def verified_tls_context() -> ssl.SSLContext:
    context = ssl.create_default_context()
    # Windows Python may not include roots installed in Windows' managed trust
    # store (for example, a locally managed enterprise root). Add only roots
    # already trusted by the OS; TLS verification remains enabled.
    if os.name == "nt" and hasattr(ssl, "enum_certificates"):
        for cert, encoding, _trust in ssl.enum_certificates("ROOT"):
            if encoding == "x509_asn":
                try:
                    context.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(cert))
                except (ssl.SSLError, ValueError):
                    continue
    return context


def _fetch_feed_once(feed_url: str) -> tuple[bytes, int]:
    if feed_url not in SOURCE_FEEDS.values() and feed_url != INDEX_URL and not re.fullmatch(re.escape(DETAIL_PREFIX) + r"\d+&lang=1&reg=48", feed_url):
        raise FeedError("source_url_not_allowlisted")
    request = Request(feed_url, headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml"})
    opener = build_opener(ApprovedRedirectHandler(), HTTPSHandler(context=verified_tls_context()))
    try:
        with opener.open(request, timeout=15 if "rbi.org.in" in feed_url else 20) as response:
            if response.status != 200:
                raise FeedError("http_error")
            payload = response.read(MAX_FEED_BYTES + 1)
            if len(payload) > MAX_FEED_BYTES:
                raise FeedError("feed_too_large")
            return payload, response.status
    except FeedError:
        raise
    except HTTPError as exc:
        delay = None
        value = exc.headers.get("Retry-After", "") if exc.headers else ""
        if value.isdigit():
            delay = float(value)
        elif value:
            try:
                date = parsedate_to_datetime(value)
                if date.tzinfo is not None:
                    delay = max(0, (date - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                pass
        raise FeedError(f"http_{exc.code}", delay) from exc
    except (URLError, TimeoutError, ssl.SSLError, OSError) as exc:
        raise FeedError("network_or_tls_error") from exc


def fetch_feed(feed_url: str) -> tuple[bytes, int]:
    # Retry only a transient network failure once. Never retry a 429 or 4xx.
    try:
        return _fetch_feed_once(feed_url)
    except FeedError as exc:
        if exc.category not in {"network_or_tls_error", "http_502", "http_503", "http_504"}:
            raise
        if exc.retry_after is not None and exc.retry_after > 5:
            raise
        time.sleep(max(1, exc.retry_after or 0))
        return _fetch_feed_once(feed_url)

def atomic_json(path: Path, value: dict, *, validate: bool = False) -> None:
    if validate and validate_news_snapshot(value):
        raise FeedError("snapshot_validation_failed")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def read_json(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise FeedError("local_snapshot_unreadable") from exc


def mark_stale(snapshot: dict, attempted_at: str, category: str, *, validate: bool = False, mode: str = "manual") -> None:
    snapshot["status"] = "stale" if snapshot.get("articles") else "unavailable"
    snapshot["last_attempted_at"] = attempted_at
    snapshot["last_error_category"] = category
    snapshot["update_mode"] = mode
    atomic_json(SNAPSHOT_PATH, snapshot, validate=validate)


def update_snapshot(new_articles: list[dict], checked_at: str, source_checks: dict[str, dict], *, validate: bool = False, mode: str = "manual") -> tuple[int, int]:
    snapshot = read_json(SNAPSHOT_PATH)
    old_articles = snapshot.get("articles")
    if not isinstance(old_articles, list):
        raise FeedError("local_snapshot_invalid")
    by_id = {str(article.get("id")): article for article in old_articles if isinstance(article, dict) and article.get("id")}
    old_count = len(by_id)
    by_url = {article_key(a["source_url"]): a["id"] for a in by_id.values() if a.get("source_url")}
    for article in new_articles:
        key = article_key(article["source_url"])
        ident = by_url.get(key, article["id"])
        previous = by_id.get(ident)
        if previous:
            # A later incomplete feed must not discard previously known metadata.
            merged = previous.copy()
            if not merged.get("published_at") and article.get("published_at"):
                merged["published_at"] = article["published_at"]
                merged["publication_date_status"] = article["publication_date_status"]
                if article.get("publication_timezone_status"):
                    merged["publication_timezone_status"] = article["publication_timezone_status"]
            if not merged.get("summary") and article.get("summary"):
                merged["summary"] = article["summary"]
            by_id[ident] = merged
        else:
            match = next((i for i, a in by_id.items() if a.get("published_at") and article.get("published_at")
                and a["published_at"][:10] == article["published_at"][:10] and similar_title(a.get("title", ""), article["title"])), None)
            if match:
                by_url[key] = match
            else:
                by_id[ident] = article
                by_url[key] = ident
    articles = sorted(by_id.values(), key=lambda article: (str(article.get("published_at") or ""), str(article.get("feed_observed_at") or "")), reverse=True)[:500]
    snapshot["articles"] = articles
    snapshot["last_attempted_at"] = checked_at
    snapshot["update_mode"] = mode
    # This timestamp means the approved source was fetched and parsed
    # successfully, including a valid feed with zero relevant entries.
    snapshot["last_successful_update"] = checked_at
    successful_checks = any(check.get("status") in {"success", "success_empty"} for check in source_checks.values())
    snapshot["status"] = ("ok" if new_articles else ("stale" if articles else "empty")) if successful_checks else ("stale" if articles else "unavailable")
    if any(c.get("status") == "failed" for c in source_checks.values()):
        snapshot["status"] = "partial" if new_articles else ("stale" if articles else "unavailable")
        snapshot["last_error_category"] = "partial_source_failure"
    else:
        snapshot.pop("last_error_category", None)
    snapshot["source_checks"] = merge_source_checks(snapshot.get("source_checks", {}), source_checks)
    category_counts: dict[str, int] = {}
    for article in articles:
        category = article.get("category")
        if isinstance(category, str):
            category_counts[category] = category_counts.get(category, 0) + 1
    snapshot["category_counts"] = category_counts
    # Editions follow source publication dates, never ingestion dates.
    by_day = {}
    for article in articles:
        published = article.get("published_at")
        if published:
            day = datetime.fromisoformat(published.replace("Z", "+00:00")).astimezone(IST).date().isoformat()
            by_day.setdefault(day, []).append(article["id"])
    snapshot["editions"] = [{"date": day, "article_ids": ids} for day, ids in sorted(by_day.items(), reverse=True)[:120]]
    if by_day:
        snapshot["edition_date"] = max(by_day)
    kept_ids = {article["id"] for article in articles}
    for edition in snapshot.get("editions", []):
        edition["article_ids"] = [i for i in edition.get("article_ids", []) if i in kept_ids]
    for edition in snapshot.get("publication_editions", []):
        edition["article_ids"] = [i for i in edition.get("article_ids", []) if i in kept_ids]
    if any(a.get("published_at") for a in new_articles):
        record_edition(snapshot, checked_at, os.environ.get("UDYAM_EDITION_CRON", ""), os.environ.get("UDYAM_EDITION_REFERENCE"))
    atomic_json(SNAPSHOT_PATH, snapshot, validate=validate)
    return len(articles), max(0, len(articles) - old_count)


def merge_source_checks(previous: dict, current: dict) -> dict:
    result = dict(previous)
    for key, check in current.items():
        old = previous.get(key, {})
        last = old.get("last_successful_at")
        if not last and old.get("status") in {"success", "success_empty"}:
            last = old.get("checked_at")
        if check.get("status") in {"success", "success_empty"}:
            last = check.get("checked_at")
        result[key] = dict(check)
        if last:
            result[key]["last_successful_at"] = last
    return result


@contextmanager
def snapshot_lock(path: Path):
    # An atomic directory creation works on Windows and Linux. Never remove a lock
    # owned by another process; a crash may require manual recovery.
    lock = path.with_name("." + path.name + ".lock")
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise FeedError("update_already_running") from exc
    try:
        yield
    finally:
        lock.rmdir()


def main() -> int:
    global SNAPSHOT_PATH
    parser = argparse.ArgumentParser(description="Fetch approved PIB RSS feeds and update the Udyam Times static JSON snapshot.")
    parser.add_argument("--check-only", action="store_true", help="verify and parse the approved feed without writing the snapshot")
    parser.add_argument("--update-mode", choices=("manual", "github_actions"), default="manual")
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT_PATH,
                        help="target news snapshot (useful for isolated verification)")
    args = parser.parse_args()
    SNAPSHOT_PATH = args.snapshot.resolve()
    try:
        if args.check_only:
            return run_ingestion(args)
        with snapshot_lock(SNAPSHOT_PATH):
            return run_ingestion(args)
    except (FeedError, OSError) as exc:
        category = exc.category if isinstance(exc, FeedError) else "local_io_error"
        print(f"Udyam Times ingestion did not update: {category}", file=sys.stderr)
        return 2


def run_ingestion(args) -> int:
    # Reject an invalid baseline before fetching or replacing anything.
    if validate_news_snapshot(read_json(SNAPSHOT_PATH)):
        raise FeedError("local_snapshot_invalid")
    checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    try:
        registry = read_json(REGISTRY_PATH)
        records = {item.get("id"): item for item in registry.get("sources", []) if isinstance(item, dict)}
        enabled = [source_id for source_id, feed_url in SOURCE_FEEDS.items()
                   if records.get(source_id, {}).get("ingestion_enabled") is True
                   and records.get(source_id, {}).get("feed_url") == feed_url]
        index_enabled = records.get("pib-index", {}).get("ingestion_enabled") is True and records.get("pib-index", {}).get("feed_url") == INDEX_URL
        if not enabled and not index_enabled:
            raise FeedError("no_approved_sources_enabled")

        articles: list[dict] = []
        checks: dict[str, dict] = {}
        failures: list[tuple[str, str]] = []
        for source_id in enabled:
            try:
                payload, http_status = fetch_feed(SOURCE_FEEDS[source_id])
                parsed_articles, stats = parse_feed_report(payload, checked_at, source_id)
                articles.extend(parsed_articles)
                checks[source_id] = {
                    "status": "success" if stats["unique_relevant_articles"] else "success_empty",
                    "http_status": http_status,
                    **stats,
                    "category_counts": _category_counts(parsed_articles),
                    "checked_at": checked_at,
                }
                print(f"{source_id}: HTTP {http_status}; fetched {stats['fetched_items']}; parsed {stats['successfully_parsed_items']}; relevant {stats['relevant_items']}; unique {stats['unique_relevant_articles']}; rejected {stats['rejected_items']}; missing dates {stats['missing_publication_dates']}")
            except FeedError as exc:
                failures.append((source_id, exc.category))
                checks[source_id] = {"status": "failed", "error_category": exc.category, "checked_at": checked_at}
                print(f"{source_id}: unavailable ({exc.category})")

        if index_enabled:
            def index_fetch(url):
                try:
                    return fetch_feed(url) if url == INDEX_URL else _fetch_feed_once(url)
                except FeedError as exc:
                    if url == INDEX_URL:
                        raise
                    raise ValueError(exc.category) from exc
            try:
                indexed, stats = ingest_index(index_fetch, checked_at)
                if stats["detail_attempts"] and not indexed:
                    raise FeedError("pib_details_unavailable")
                articles.extend(indexed)
                checks["pib-index"] = {**stats, "checked_at": checked_at}
                if stats["status"] == "partial":
                    failures.append(("pib-index", "pib_details_partial"))
                print(f"pib-index: {len(indexed)} dated articles; {stats['detail_unavailable']} detail failures")
            except FeedError as exc:
                failures.append(("pib-index", exc.category))
                checks["pib-index"] = {"status": "failed", "error_category": exc.category, "checked_at": checked_at}
        if args.check_only:
            return 2 if failures else 0
        if failures and not articles and not any(item.get("status") == "success_empty" for item in checks.values()):
            snapshot = read_json(SNAPSHOT_PATH)
            snapshot["source_checks"] = merge_source_checks(snapshot.get("source_checks", {}), checks)
            mark_stale(snapshot, checked_at, failures[0][1], validate=True, mode=args.update_mode)
            return 2

        # Deduplicate across sources by canonical official URL. Keep the first
        # source/feed occurrence and never replace an existing article's data.
        unique = {}
        for article in articles:
            unique.setdefault(article_key(article["source_url"]), article)
        combined = sorted(unique.values(), key=lambda item: (item.get("published_at") or "", item.get("feed_observed_at", "")), reverse=True)
        total, added = update_snapshot(combined, checked_at, checks, validate=True, mode=args.update_mode)
        category_counts = _category_counts(combined)
        print(f"Snapshot: {total} unique articles; {added} newly added; by category {category_counts}; source failures {len(failures)}")
        return 2 if failures else 0
    except FeedError as exc:
        category = exc.category
        if not args.check_only:
            try:
                mark_stale(read_json(SNAPSHOT_PATH), checked_at, category, validate=True, mode=args.update_mode)
            except FeedError:
                pass
        print(f"Udyam Times ingestion did not update: {category}", file=sys.stderr)
        return 2


def _category_counts(articles: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for article in articles:
        category = article.get("category")
        if isinstance(category, str):
            counts[category] = counts.get(category, 0) + 1
    return counts


if __name__ == "__main__":
    raise SystemExit(main())
