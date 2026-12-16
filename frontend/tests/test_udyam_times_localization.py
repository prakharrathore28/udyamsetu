import json
from pathlib import Path
import pytest

from frontend.scripts.review_udyam_times_localization import ReleaseParser, release_id, review
from frontend.scripts.import_udyam_times_translations import import_drafts, numbers, snapshot_sources

ROOT = Path(__file__).resolve().parents[2]


def test_pib_release_validation_and_language_links():
    assert release_id("https://pib.gov.in/PressReleasePage.aspx?PRID=123") == "123"
    for url in ("http://pib.gov.in/PressReleasePage.aspx?PRID=123",
                "https://pib.gov.in.evil.test/PressReleasePage.aspx?PRID=123",
                "https://pib.gov.in/PressReleasePage.aspx?PRID=123&prid=456",
                "https://user@pib.gov.in/PressReleasePage.aspx?PRID=123"):
        assert release_id(url) is None
    parser = ReleaseParser()
    parser.feed('<html lang="en"><input id="hyDPerMId" value="123">'
                '<h1 id="titleH2">A &amp; B</h1>'
                '<a href="/PressReleasePage.aspx?PRID=456">Hindi</a></html>')
    assert (parser.language, parser.release, parser.title) == ("en", "123", "A & B")
    assert parser.links["hi"].endswith("PRID=456")


def test_published_cache_matches_snapshot_and_preserves_editorial():
    news = json.loads((ROOT / "frontend/assets/udyam-times.json").read_text(encoding="utf-8-sig"))
    cache = json.loads((ROOT / "frontend/assets/udyam-times-localization.json").read_text(encoding="utf-8-sig"))
    for article in news["articles"]:
        if article["id"] not in cache["articles"]:
            assert article.get("source_language") in {"en", "hi"}
            continue
        entry = cache["articles"][article["id"]]
        assert entry["original_title"] == article["title"]
        assert entry["original_url"] == article["source_url"]
        for variant in entry["variants"].values():
            assert release_id(variant["source_url"]) == variant["release_id"]
    result = review({"articles": []}, {"editorial": cache["editorial"]}, 1)
    assert result["editorial"] == cache["editorial"]


def test_local_draft_import_rejects_markup_unknown_sources_and_changed_numbers():
    source = "Fund of ₹10,000 crore"
    known = {source: "en"}
    row = {"source_text": source, "source_language": "en", "language": "hi",
           "text": "₹10,000 करोड़ का कोष"}
    assert numbers(row["text"]) == numbers(source)
    cache = {"editorial": {}}
    assert import_drafts([row], cache, known)["editorial"][source]["translations"]["hi"]["kind"] == "machine_translation"
    for bad in ({"text": "<b>10000</b>"}, {"text": "₹20,000"}, {"source_text": "unknown"}):
        with pytest.raises(ValueError):
            import_drafts([{**row, **bad}], {"editorial": {}}, known)


def test_new_snapshot_article_text_is_available_for_reviewed_local_translation():
    article = {"id": "new-release", "title": "New rural food processing update",
               "summary": "Support for 2,000 units", "source_url": "https://pib.gov.in/PressReleasePage.aspx?PRID=123",
               "source_language": "en"}
    known = snapshot_sources([article], {})
    assert known[article["title"]] == "en"
    assert known[article["summary"]] == "en"
    localized = snapshot_sources([article], {"new-release": {
        "original_title": article["title"], "original_url": article["source_url"], "original_language": "hi"}})
    assert localized[article["title"]] == "hi"
