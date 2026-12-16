"""Isolated tests for scheduled ingestion and snapshot safety."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import zipfile

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import ingest_udyam_times as ingest
import validate_udyam_times_news as validator
import udyam_times_artifact as artifact

URL = "https://pib.gov.in/PressReleasePage.aspx?PRID=123456"
STAMP = "2026-12-14T10:00:00Z"
FEED = f"<rss><channel><item><title>Farmers and agriculture</title><link>{URL}</link><pubDate>Mon, 14 Dec 2026 10:00:00 +0000</pubDate></item></channel></rss>".encode()
EMPTY = b"<rss><channel></channel></rss>"


@pytest.fixture
def target(tmp_path, monkeypatch):
    path = tmp_path / "news.json"
    path.write_text(json.dumps({"schema_version": 1, "status": "empty", "articles": [],
                               "last_successful_update": None, "editions": [], "source_checks": {}}), encoding="utf-8")
    original_read = ingest.read_json
    def isolated_read(file):
        value = original_read(file)
        if file == ingest.REGISTRY_PATH:
            for source in value.get("sources", []):
                if source.get("id") == "pib-index":
                    source["ingestion_enabled"] = False
        return value
    monkeypatch.setattr(ingest, "read_json", isolated_read)
    monkeypatch.setattr(ingest, "SNAPSHOT_PATH", path)
    monkeypatch.setattr(sys, "argv", ["ingest", "--snapshot", str(path), "--update-mode", "github_actions"])
    return path


def test_success_duplicate_and_empty_preserve(target, monkeypatch):
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: (FEED, 200))
    assert ingest.main() == 0
    first = json.loads(target.read_text(encoding="utf-8"))
    assert len(first["articles"]) == 1
    assert first["articles"][0]["id"] == hashlib.sha256(URL.encode()).hexdigest()[:24]
    assert first["update_mode"] == "github_actions"
    assert not validator.validate(first)
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: (EMPTY, 200))
    assert ingest.main() == 0
    second = json.loads(target.read_text(encoding="utf-8"))
    assert second["articles"] == first["articles"]
    assert second["status"] == "stale"
    assert all(c["last_successful_at"] for c in second["source_checks"].values())


def test_partial_and_complete_failure_preserve_data(target, monkeypatch):
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: (FEED, 200))
    assert ingest.main() == 0
    original = json.loads(target.read_text(encoding="utf-8"))
    calls = iter([(FEED, 200), ingest.FeedError("network_or_tls_error"),
                  (EMPTY, 200), (EMPTY, 200), (EMPTY, 200)])
    def partial(_):
        result = next(calls)
        if isinstance(result, Exception):
            raise result
        return result
    monkeypatch.setattr(ingest, "fetch_feed", partial)
    assert ingest.main() == 2
    partial_snapshot = json.loads(target.read_text(encoding="utf-8"))
    assert partial_snapshot["status"] == "partial"
    assert partial_snapshot["articles"] == original["articles"]
    assert any(c["status"] == "failed" and c["last_successful_at"]
               for c in partial_snapshot["source_checks"].values())
    def failed(_):
        raise ingest.FeedError("network_or_tls_error")
    monkeypatch.setattr(ingest, "fetch_feed", failed)
    assert ingest.main() == 2
    final = json.loads(target.read_text(encoding="utf-8"))
    assert final["articles"] == original["articles"]
    assert final["last_successful_update"] == partial_snapshot["last_successful_update"]
    assert final["status"] == "stale"
    assert not validator.validate(final)


def test_malformed_and_timeout_are_sanitized(target, monkeypatch):
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: (b"<rss>", 200))
    assert ingest.main() == 2
    result = json.loads(target.read_text(encoding="utf-8"))
    assert all(c["error_category"] == "invalid_feed_xml" for c in result["source_checks"].values())
    def timeout(_):
        raise ingest.FeedError("network_or_tls_error")
    monkeypatch.setattr(ingest, "fetch_feed", timeout)
    assert ingest.main() == 2
    assert json.loads(target.read_text(encoding="utf-8"))["articles"] == []


def test_invalid_baseline_and_concurrent_lock_never_write(target, monkeypatch):
    original = target.read_bytes()
    with ingest.snapshot_lock(target):
        assert ingest.main() == 2
        assert target.read_bytes() == original
    target.write_text('{"schema_version": 99}', encoding="utf-8")
    invalid = target.read_bytes()
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: pytest.fail("unexpected network"))
    assert ingest.main() == 2
    assert target.read_bytes() == invalid


def test_urls_redirects_validation_and_ist(target, monkeypatch):
    with pytest.raises(ingest.FeedError):
        ingest.fetch_feed("https://example.org/feed")
    with pytest.raises(ingest.FeedError):
        ingest.ApprovedRedirectHandler().redirect_request(None, None, 302, "", {}, "https://example.org/")
    assert not validator.source_url("https://pib.gov.in.evil.test/x")
    assert not validator.source_url("https://user@pib.gov.in/x")
    assert datetime(2026, 12, 15, 1, 30, tzinfo=timezone.utc).astimezone(ingest.INDIA_TIMEZONE).hour == 7
    assert datetime(2026, 12, 15, 13, 30, tzinfo=timezone.utc).astimezone(ingest.INDIA_TIMEZONE).hour == 19
    before = target.read_bytes()
    with pytest.raises(ingest.FeedError):
        ingest.atomic_json(target, {"schema_version": 99}, validate=True)
    assert target.read_bytes() == before


def test_artifact_restore_is_validated_and_baseline_bound(target):
    raw = target.read_bytes()
    def archive(snapshot, base):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("udyam-times.json", snapshot)
            z.writestr("base-sha256.txt", base)
        return out.getvalue()
    assert not artifact.restore_archive(archive(raw, "old"), "new", target)
    assert target.read_bytes() == raw
    with pytest.raises(ValueError):
        artifact.restore_archive(archive(b'{"schema_version":99}', "new"), "new", target)
    assert target.read_bytes() == raw
    assert artifact.restore_archive(archive(raw, "new"), "new", target)


def test_localization_artifact_is_validated_and_baseline_bound(target, tmp_path):
    raw = target.read_bytes()
    locale = {"schema_version": 1, "articles": {
        "a" * 24: {"original_url": URL, "original_title": "Farmers earn ₹500", "original_language": "en",
                   "variants": {"hi": {"title": "किसानों को ₹500", "source_url":
                       "https://pib.gov.in/PressReleasePage.aspx?PRID=123457", "release_id": "123457",
                       "kind": "pib_official"}}}},
        "editorial": {"Farmers earn ₹500": {"source_language": "en", "translations": {
            "mr": {"text": "शेतकऱ्यांना ₹500", "kind": "machine_translation", "review_status": "unreviewed"}}}}}
    locale_bytes = json.dumps(locale, ensure_ascii=False).encode()
    assert artifact.checked_localization(locale_bytes) == locale
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("udyam-times.json", raw)
        z.writestr("base-sha256.txt", "news-base")
        z.writestr("udyam-times-localization.json", locale_bytes)
        z.writestr("base-localization-sha256.txt", "locale-base")
    locale_target = tmp_path / "localization.json"
    locale_target.write_text('{"schema_version":1,"articles":{},"editorial":{}}', encoding="utf-8")
    old_locale = locale_target.read_bytes()
    assert not artifact.restore_archive(out.getvalue(), "news-base", target, "wrong", locale_target)
    assert locale_target.read_bytes() == old_locale
    assert artifact.restore_archive(out.getvalue(), "news-base", target, "locale-base", locale_target)
    assert json.loads(locale_target.read_text(encoding="utf-8")) == locale


def test_workflow_is_read_only_and_manual_or_scheduled():
    workflow = (SCRIPTS.parents[1] / ".github/workflows/udyam-times-update.yml").read_text(encoding="utf-8")
    assert "'30 1 * * *'" in workflow and "'30 13 * * *'" in workflow
    assert "30 */2" not in workflow and "UDYAM_EDITION_CRON" in workflow
    assert "workflow_dispatch:" in workflow and "cancel-in-progress: false" in workflow
    assert "timeout-minutes:" in workflow and "contents: read" in workflow
    assert "contents: write" not in workflow and "git push" not in workflow
    assert "actions/checkout@" in workflow and "actions/upload-artifact@" in workflow
    assert "review_udyam_times_localization.py --fetch-official --write --limit 1" in workflow

def test_equivalent_pib_links_keep_original_identifier(target, monkeypatch):
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: (FEED, 200))
    assert ingest.main() == 0
    original = json.loads(target.read_text(encoding="utf-8"))["articles"][0]
    alternative = FEED.replace(b"https://pib.gov.in/PressReleasePage.aspx",
                               b"https://www.pib.gov.in/PressReleaseIframePage.aspx")
    monkeypatch.setattr(ingest, "fetch_feed", lambda _: (alternative, 200))
    assert ingest.main() == 0
    result = json.loads(target.read_text(encoding="utf-8"))
    assert len(result["articles"]) == 1
    assert result["articles"][0]["id"] == original["id"]
    assert not validator.validate(result)


def test_invalid_metadata_types_are_rejected():
    assert validator.validate({"schema_version": 1, "status": [], "articles": []})
    assert validator.validate({"schema_version": 1, "status": "ok",
                               "articles": [{"source_id": [], "category": {}}]})
