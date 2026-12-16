"""Bounded metadata-only reader for the public PIB release index.
No article bodies are retained. Follow only release IDs from the official index.
"""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import re
import time
from udyam_times_news_policy import IST, category_for, geography

INDEX_URL = "https://www.pib.gov.in/AllRelease.aspx?MenuId=22&PMO=1&lang=1&reg=1"
DETAIL_PREFIX = "https://www.pib.gov.in/PressReleasePage.aspx?PRID="
MAX_DETAILS = 30

class IndexParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.capture = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "li":
            if self.row and self.row["date"]: self.rows.append(self.row)
            self.row = None
            self.capture = ""
        elif tag == "a":
            match = re.fullmatch(r"/PressReleseDetail\.aspx\?PRID=(\d+)", a.get("href", ""), re.I)
            if match:
                self.row = {"id": match[1], "title": "", "date": ""}
                self.capture = "title"
        elif tag == "span" and self.row and "publishdatesmall" in a.get("class", "").split():
            self.capture = "date"
    def handle_data(self, data):
        if self.row and self.capture:
            self.row[self.capture] += data
    def handle_endtag(self, tag):
        if tag == "a" and self.capture == "title":
            self.capture = ""
        elif tag in ("span", "li") and self.capture == "date" and self.row:
            self.rows.append(self.row)
            self.row = None
            self.capture = ""

def candidates(payload, now):
    parser = IndexParser()
    parser.feed(payload.decode("utf-8-sig"))
    groups = {}
    seen = set()
    for row in parser.rows:
        try:
            day = datetime.strptime(row["date"].strip().removeprefix("Posted on:").strip(), "%d %b %Y").date()
        except ValueError:
            continue
        title = " ".join(row["title"].split())
        category = category_for(title)
        if not category or row["id"] in seen or not 0 <= (now.astimezone(IST).date() - day).days <= 3:
            continue
        if not title or len(title) > 500 or "<" in title or ">" in title:
            continue
        seen.add(row["id"])
        groups.setdefault(category, []).append((row["id"], title, day, category))
    # Round-robin by sector to avoid one ministry consuming the request budget.
    result = []
    while groups and len(result) < MAX_DETAILS:
        for key in list(groups):
            result.append(groups[key].pop(0))
            if not groups[key]:
                del groups[key]
            if len(result) == MAX_DETAILS:
                break
    return result, len(parser.rows)

def publication_time(payload, day):
    text = payload.decode("utf-8", "replace")
    # The publisher prints the timestamp after its Posted On label.
    match = re.search(r"Posted\s+On:\s*(?:<[^>]*>\s*){0,4}(\d{1,2}\s+[A-Z]{3}\s+\d{4}\s+\d{1,2}:\d{2}\s*[AP]M)\s+by\s+PIB", text, re.I)
    if not match:
        return None
    try:
        dt = datetime.strptime(" ".join(match[1].split()).replace(" AM", "AM").replace(" PM", "PM").upper(), "%d %b %Y %I:%M%p").replace(tzinfo=IST)
    except ValueError:
        return None
    return dt if dt.date() == day else None

def ingest_index(fetch, checked_at, sleep=time.sleep):
    now = datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
    payload, status = fetch(INDEX_URL)
    rows, total = candidates(payload, now)
    articles = []
    failures = 0
    for prid, title, day, category in rows:
        url = DETAIL_PREFIX + prid + "&lang=1&reg=48"
        sleep(1)
        try:
            detail, _ = fetch(url)
            published = publication_time(detail, day)
        except (ValueError, OSError):
            published = None
        if not published or published > now:
            failures += 1
            continue
        stamp = published.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        articles.append({
            "id": sha256(url.encode()).hexdigest()[:24], "source_id": "pib-index",
            "title": title, "source_url": url, "published_at": stamp,
            "publication_date_status": "provided_by_publisher",
            "publication_timezone_status": "publisher_local_IST_assumed",
            "feed_observed_at": checked_at, "category": category,
            "geography": geography(title, "pib-index"), "source_language": "en",
            "verified_status": "official_source_release", "measure_status": "not_assessed_from_feed",
        })
    return articles, {"status": "partial" if failures and articles else "success" if articles else "success_empty",
                      "http_status": status, "index_items": total,
                      "detail_attempts": len(rows), "detail_unavailable": failures,
                      "unique_relevant_articles": len(articles)}
