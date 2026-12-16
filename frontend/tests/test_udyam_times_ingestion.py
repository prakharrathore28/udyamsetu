import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "ingest_udyam_times.py"
SPEC = importlib.util.spec_from_file_location("udyam_times_ingestion", SCRIPT)
ingest = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ingest)


class IngestionTests(unittest.TestCase):
    def test_only_reviewed_sources_and_schedule_are_enabled(self):
        registry = json.loads((SCRIPT.parents[1] / "assets" / "udyam-times-sources.json").read_text(encoding="utf-8"))
        self.assertTrue(registry["scheduled_ingestion_enabled"])
        enabled = [source["id"] for source in registry["sources"] if source.get("ingestion_enabled") is True]
        self.assertEqual(enabled, ["pib-mumbai", "pib-delhi", "pib-bhopal", "pib-national", "pib-index"])

    def test_parses_official_item_deduplicates_and_sanitizes_summary(self):
        payload = b'''<?xml version="1.0"?><rss version="2.0"><channel>
          <item><title>Farmers receive new agricultural support</title>
          <link>https://pib.gov.in/PressReleasePage.aspx?PRID=123</link>
          <pubDate>Mon, 14 Dec 2026 10:00:00 +0530</pubDate>
          <description><![CDATA[Official <b>farmer</b> note <script>bad()</script><a href="javascript:bad()">source</a>]]></description></item>
          <item><title>Farmers receive new agricultural support</title>
          <link>https://pib.gov.in/PressReleasePage.aspx?PRID=123</link>
          <pubDate>Mon, 14 Dec 2026 10:00:00 +0530</pubDate><description>duplicate</description></item>
        </channel></rss>'''
        articles = ingest.parse_feed(payload, "2026-12-14T00:00:00Z")
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["category"], "agriculture")
        self.assertEqual(articles[0]["source_url"], "https://pib.gov.in/PressReleasePage.aspx?PRID=123")
        self.assertIn("Official farmer note source", articles[0]["summary"])
        self.assertNotIn("bad()", articles[0]["summary"])

    def test_rejects_unapproved_article_hosts_and_invalid_xml_declarations(self):
        payload = b'''<rss><channel><item><title>MSME loan news</title><link>https://example.org/story</link>
          <pubDate>Mon, 14 Dec 2026 10:00:00 +0000</pubDate></item></channel></rss>'''
        self.assertEqual(ingest.parse_feed(payload, "2026-12-14T00:00:00Z"), [])
        with self.assertRaises(ingest.FeedError):
            ingest.parse_feed(b'<!DOCTYPE rss [<!ENTITY x "y">]><rss/>', "2026-12-14T00:00:00Z")
        with self.assertRaises(ingest.FeedError):
            ingest.parse_feed('<!DOCTYPE rss><rss/>'.encode("utf-16"), "2026-12-14T00:00:00Z")

    def test_empty_success_preserves_old_articles_and_records_source_check(self):
        old = {"schema_version": 1, "articles": [{"id": "keep", "published_at": "2026-01-01T00:00:00Z"}],
               "last_successful_update": "2026-01-02T00:00:00Z", "source_checks": {}}
        with tempfile.TemporaryDirectory() as directory:
            snapshot_path = Path(directory) / "snapshot.json"
            snapshot_path.write_text(json.dumps(old), encoding="utf-8")
            original_path = ingest.SNAPSHOT_PATH
            ingest.SNAPSHOT_PATH = snapshot_path
            try:
                ingest.update_snapshot([], "2026-12-14T00:00:00Z", {"pib-delhi": {"status": "success_empty", "http_status": 200, "article_count": 0}})
                actual = json.loads(snapshot_path.read_text(encoding="utf-8"))
            finally:
                ingest.SNAPSHOT_PATH = original_path
        self.assertEqual(actual["articles"], old["articles"])
        self.assertEqual(actual["status"], "stale")
        self.assertEqual(actual["last_successful_update"], "2026-12-14T00:00:00Z")
        self.assertEqual(actual["source_checks"]["pib-delhi"]["article_count"], 0)

    def test_empty_snapshot_is_honestly_empty_after_success(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot_path = Path(directory) / "snapshot.json"
            snapshot_path.write_text(json.dumps({"articles": [], "source_checks": {}}), encoding="utf-8")
            original_path = ingest.SNAPSHOT_PATH
            ingest.SNAPSHOT_PATH = snapshot_path
            try:
                ingest.update_snapshot([], "2026-12-14T00:00:00Z", {"pib-delhi": {"status": "success_empty", "http_status": 200, "article_count": 0}})
                actual = json.loads(snapshot_path.read_text(encoding="utf-8"))
            finally:
                ingest.SNAPSHOT_PATH = original_path
        self.assertEqual(actual["status"], "empty")
        self.assertEqual(actual["articles"], [])
        self.assertEqual(actual["source_checks"]["pib-delhi"]["status"], "success_empty")

    def test_failed_source_preserves_articles_and_last_successful_timestamp(self):
        old = {"status": "ok", "articles": [{"id": "keep"}], "last_successful_update": "2026-01-02T00:00:00Z"}
        with tempfile.TemporaryDirectory() as directory:
            snapshot_path = Path(directory) / "snapshot.json"
            snapshot_path.write_text(json.dumps(old), encoding="utf-8")
            original_path = ingest.SNAPSHOT_PATH
            ingest.SNAPSHOT_PATH = snapshot_path
            try:
                ingest.mark_stale(ingest.read_json(snapshot_path), "2026-12-14T00:00:00Z", "network_or_tls_error")
                actual = json.loads(snapshot_path.read_text(encoding="utf-8"))
            finally:
                ingest.SNAPSHOT_PATH = original_path
        self.assertEqual(actual["articles"], old["articles"])
        self.assertEqual(actual["last_successful_update"], old["last_successful_update"])
        self.assertEqual(actual["status"], "stale")

    def test_hindi_feed_headlines_are_categorized_without_translating_them(self):
        payload = '''<rss><channel><item><title>निर्यात कृषि समाचार</title>
          <link>https://pib.gov.in/PressReleasePage.aspx?PRID=456</link></item></channel></rss>'''.encode()
        articles, stats = ingest.parse_feed_report(payload, "2026-12-14T00:00:00Z", "pib-delhi")
        self.assertEqual(articles[0]["title"], "निर्यात कृषि समाचार")
        self.assertEqual(articles[0]["category"], "trade")
        self.assertIsNone(articles[0]["published_at"])
        self.assertEqual(articles[0]["publication_date_status"], "not_provided_in_feed")
        self.assertEqual(stats["fetched_items"], 1)
        self.assertEqual(stats["successfully_parsed_items"], 1)
        self.assertEqual(stats["relevant_items"], 1)


if __name__ == "__main__":
    unittest.main()
