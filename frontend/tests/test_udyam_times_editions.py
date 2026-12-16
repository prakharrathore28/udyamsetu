import json
from datetime import datetime, timezone, date
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pib_index_news as index
import udyam_times_editions as editions
import validate_udyam_times_news as validator

def dt(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))

def test_slots_timezone_midnight_and_late_runs():
    assert editions.edition_slot(dt("2026-12-16T01:30:00Z"), cron="30 1 * * *")["id"] == "2026-12-16-morning"
    assert editions.edition_slot(dt("2026-12-16T13:30:00Z"), cron="30 13 * * *")["id"] == "2026-12-16-evening"
    assert editions.edition_slot(dt("2026-12-16T00:00:00Z"), cron="30 1 * * *")["id"] == "2026-12-15-morning"
    assert editions.edition_slot(dt("2026-12-15T19:00:00Z"))["id"] == "2026-12-15-evening"
    assert editions.edition_slot(dt("2026-12-16T02:00:00Z"), cron="30 1 * * *")["scheduled_at"] == "2026-12-16T01:30:00Z"

def test_duplicate_editions_and_undated_articles():
    snap={"articles":[{"id":"a","published_at":"2026-12-16T01:00:00Z","publication_date_status":"provided_by_publisher"},
                      {"id":"b","published_at":None,"publication_date_status":"not_provided_in_feed"}]}
    editions.record_edition(snap,"2026-12-16T01:31:00Z","30 1 * * *")
    editions.record_edition(snap,"2026-12-16T02:00:00Z","30 1 * * *")
    assert len(snap["publication_editions"])==1
    assert snap["publication_editions"][0]["review_status"]=="candidate"
    assert snap["publication_editions"][0]["article_ids"]==["a"]

def test_index_metadata_and_date_validation():
    raw=b"""<ul><li><a href='/PressReleseDetail.aspx?PRID=123'>Farmers and agriculture</a><span class='publishdatesmall'>Posted on: 15 Dec 2026</li>
    <li><a href='https://evil.example/'>Bad</a><span class='publishdatesmall'>Posted on: 15 Dec 2026</span></li></ul>"""
    rows,count=index.candidates(raw,dt("2026-12-15T15:00:00Z"))
    assert count==1 and rows[0][0]=="123" and rows[0][3]=="agriculture"
    stamp=b"Posted On: 15 DEC 2026 7:30PM by PIB Delhi"
    assert index.publication_time(stamp,date(2026,12,15)).astimezone(timezone.utc).hour==14
    assert index.publication_time(stamp,date(2026,12,14)) is None
    assert index.publication_time(b"no date",date(2026,12,15)) is None

def test_index_failed_detail_does_not_fabricate():
    raw=b"<li><a href='/PressReleseDetail.aspx?PRID=123'>Farmers and agriculture</a><span class='publishdatesmall'>Posted on: 15 Dec 2026</li>"
    def fetch(url):
        return (raw,200) if url==index.INDEX_URL else (b"missing timestamp",200)
    articles,stats=index.ingest_index(fetch,"2026-12-15T15:00:00Z",sleep=lambda _:None)
    assert not articles and stats["detail_unavailable"]==1
