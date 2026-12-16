"""Import reviewed-for-structure local translation drafts. No network or API keys."""
import argparse
import json
from pathlib import Path
import re
import unicodedata

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LANGUAGES = {"en", "hi", "ur", "mr"}


def read(name):
    return json.loads((ASSETS / name).read_text(encoding="utf-8-sig"))


def plain(value):
    return (isinstance(value, str) and 0 < len(value) <= 4000 and
            not re.search(r"[<>\x00-\x08\x0b\x0c\x0e-\x1f]", value))


def numbers(value):
    normalized = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in value)
    return sorted(x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", normalized))


def snapshot_sources(articles, entries):
    """Index current snapshot text, including articles not yet in the translation cache."""
    known = {}
    for article in articles:
        entry = entries.get(article.get("id"), {})
        matches = (entry.get("original_title") == article.get("title")
                   and entry.get("original_url") == article.get("source_url"))
        source_language = entry.get("original_language") if matches else article.get("source_language")
        if source_language not in LANGUAGES:
            continue
        if plain(article.get("title")):
            known[article["title"]] = source_language
        if plain(article.get("summary")):
            known[article["summary"]] = source_language
    return known


def known_sources():
    known = {}
    entries = read("udyam-times-localization.json")["articles"]
    for a in entries.values():
        known[a["original_title"]] = a["original_language"]
        if a.get("original_summary"):
            known[a["original_summary"]] = a["original_language"]
    known.update(snapshot_sources(read("udyam-times.json")["articles"], entries))
    for edition in read("udyam-times-budget.json")["editions"]:
        for a in edition.get("allocations", []):
            if a.get("category"):
                known[a["category"]] = "en"
        for a in edition.get("announcements", []):
            for value in [a.get("title"), a.get("summary"), *a.get("impact", {}).values()]:
                if plain(value):
                    known[value] = "en"
    for a in read("udyam-times-impact.json")["analyses"]:
        for key in ("announcement", "region", "funding", "eligibility", "application_instructions"):
            if plain(a["facts"].get(key)):
                known[a["facts"][key]] = a.get("content_language", "en")
        for value in a["interpretation"].values():
            for item in value if isinstance(value, list) else [value]:
                if plain(item):
                    known[item] = a.get("content_language", "en")
    return known


def import_drafts(rows, cache, known):
    if not isinstance(rows, list) or len(rows) > 500:
        raise ValueError("Expected a bounded list of translation drafts")
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid draft")
        source, origin, target, translated = (row.get(k) for k in ("source_text", "source_language", "language", "text"))
        if (not plain(source) or not plain(translated) or origin not in LANGUAGES or target not in LANGUAGES
                or origin == target or known.get(source) != origin or numbers(source) != numbers(translated)):
            raise ValueError("Unrecognized source, language, unsafe text or changed numbers")
        entry = cache["editorial"].setdefault(source, {"source_language": origin, "translations": {}})
        if entry["source_language"] != origin:
            raise ValueError("Conflicting source language")
        entry["translations"][target] = {"text": translated, "kind": "machine_translation", "review_status": "unreviewed"}
    return cache


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, help="Local JSON array of translation drafts")
    parser.add_argument("--write", action="store_true", help="Write the validated cache")
    args = parser.parse_args()
    if not args.input.is_file() or args.input.stat().st_size > 256_000:
        parser.error("Input must be a local JSON file under 256 KB")
    cache_path = ASSETS / "udyam-times-localization.json"
    cache = import_drafts(json.loads(args.input.read_text(encoding="utf-8-sig")),
                          read(cache_path.name), known_sources())
    print("Translation drafts validated")
    if args.write:
        temporary = cache_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(cache_path)


if __name__ == "__main__":
    main()
