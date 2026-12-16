"""Manually review publisher-linked PIB headline translations. No background or paid calls.

Run with --fetch-official --write to update the public localization cache.
Only same-publisher language links exposed by the original PIB release are followed.
Editorial translations are preserved from the existing cache.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[2]
NEWS = ROOT / "frontend/assets/udyam-times.json"
CACHE = ROOT / "frontend/assets/udyam-times-localization.json"
LANGUAGES = {"english": "en", "hindi": "hi", "हिन्दी": "hi", "हिंदी": "hi",
             "urdu": "ur", "اردو": "ur", "marathi": "mr", "मराठी": "mr"}
CODES = {"en", "hi", "ur", "mr"}
MAX_BYTES = 3_000_000


def clean(value: str) -> str:
    return " ".join(value.split())


def release_id(url: str) -> str | None:
    try:
        u = urlsplit(url)
        if (u.scheme != "https" or u.hostname not in {"pib.gov.in", "www.pib.gov.in"}
                or u.username or u.password or u.port not in (None, 443)
                or u.path.lower() not in {"/pressreleasepage.aspx", "/pressreleaseiframepage.aspx"}):
            return None
        ids = [v for k, values in parse_qs(u.query).items() if k.lower() == "prid" for v in values]
        return ids[0] if len(ids) == 1 and re.fullmatch(r"[0-9]{1,12}", ids[0]) else None
    except ValueError:
        return None


class SameReleaseRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not release_id(newurl) or release_id(newurl) != release_id(req.full_url):
            raise ValueError("redirect outside the requested PIB release")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class ReleaseParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.language = ""
        self.release = ""
        self.title = ""
        self.in_title = False
        self.anchor = None
        self.links = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.language = (a.get("lang") or "").lower().split("-")[0]
        if a.get("id", "").lower() == "hydpermid":
            self.release = a.get("value", "")
        if tag == "h1" and a.get("id", "").lower() == "titleh2":
            self.in_title = True
        if tag == "a":
            self.anchor = [a.get("href") or "", []]

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.anchor is not None:
            self.anchor[1].append(data)

    def handle_endtag(self, tag):
        if tag == "h1":
            self.in_title = False
        if tag == "a" and self.anchor is not None:
            href, parts = self.anchor
            language = LANGUAGES.get(clean(" ".join(parts)).casefold())
            if language and href:
                self.links[language] = href
            self.anchor = None


def fetch_release(url: str, opener) -> ReleaseParser:
    expected = release_id(url)
    if not expected:
        raise ValueError("invalid source URL")
    request = Request(url, headers={"User-Agent": "UdyamTimes/1.0 manual-language-review"})
    with opener.open(request, timeout=15) as response:
        if response.status != 200:
            raise ValueError("source unavailable")
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("source too large")
    parser = ReleaseParser()
    parser.feed(data.decode("utf-8", errors="replace"))
    if parser.release != expected or parser.language not in CODES or not clean(parser.title):
        raise ValueError("release identity or language unavailable")
    return parser


def review(news: dict, old: dict, limit: int) -> dict:
    opener = build_opener(SameReleaseRedirect())
    cache, output = {}, {}
    previous = old.get("articles", {})
    # Review only new PIB releases. Never fetch RBI pages or repeat a bound review.
    candidates = [a for a in news.get("articles", []) if release_id(a.get("source_url", ""))
                  and not (previous.get(a.get("id"), {}).get("original_url") == a.get("source_url")
                           and previous.get(a.get("id"), {}).get("original_title") == a.get("title"))]
    for article in candidates[:min(limit, 5)]:
        ident, original, title = article["id"], article["source_url"], article["title"]
        prid = release_id(original)
        if not prid:
            continue
        entry = {"original_url": original, "original_title": title, "variants": {}}
        try:
            page_url = "https://www.pib.gov.in/PressReleasePage.aspx?PRID=" + prid
            if prid not in cache:
                cache[prid] = fetch_release(page_url, opener)
                time.sleep(1)
            page = cache[prid]
            if clean(page.title) != clean(title):
                raise ValueError("source headline changed")
            entry["original_language"] = page.language
            # PIB assigns distinct IDs to translations. Follow only language links
            # explicitly published on an already verified release, at most four languages.
            queue = [(page_url, page)]
            seen = {page.release}
            while queue and len(seen) <= 12:
                parent_url, parent = queue.pop(0)
                for code, href in parent.links.items():
                    target = urljoin(parent_url, href)
                    target_id = release_id(target)
                    if not target_id or target_id in seen or code == page.language or code in entry["variants"]:
                        continue
                    seen.add(target_id)
                    try:
                        if target_id not in cache:
                            cache[target_id] = fetch_release(target, opener)
                            time.sleep(1)
                        variant = cache[target_id]
                        if variant.language == code:
                            entry["variants"][code] = {"title": clean(variant.title), "source_url": target,
                                                      "release_id": variant.release, "kind": "pib_official"}
                            queue.append((target, variant))
                    except (ValueError, OSError):
                        continue
        except (ValueError, OSError):
            prior = previous.get(ident, {})
            if prior.get("original_url") == original and prior.get("original_title") == title:
                entry = prior
        if entry.get("original_language"):
            output[ident] = entry
    # Preserve previously reviewed entries outside this run if their originals still match.
    for article in news.get("articles", []):
        prior = previous.get(article["id"], {})
        if (article["id"] not in output and prior.get("original_url") == article["source_url"]
                and prior.get("original_title") == article["title"]):
            output[article["id"]] = prior
    return {"schema_version": 1, "articles": output, "editorial": old.get("editorial", {})}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-official", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--limit", type=int, default=20, choices=range(1, 101))
    args = parser.parse_args()
    if not args.fetch_official:
        parser.error("explicit --fetch-official is required")
    news = json.loads(NEWS.read_text(encoding="utf-8-sig"))
    old = json.loads(CACHE.read_text(encoding="utf-8-sig")) if CACHE.exists() else {}
    result = review(news, old, args.limit)
    print("Official language matches:", {lang: sum(
        lang == entry.get("original_language") or lang in entry.get("variants", {})
        for entry in result["articles"].values()) for lang in sorted(CODES)})
    if args.write:
        temporary = CACHE.with_suffix(".tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(CACHE)


if __name__ == "__main__":
    main()



