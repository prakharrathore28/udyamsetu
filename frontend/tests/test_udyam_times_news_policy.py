from pathlib import Path
import sys
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ingest_udyam_times as ingest
from udyam_times_news_policy import category_for, geography, similar_title

@pytest.mark.parametrize('title,category',[
    ('Fisheries aquaculture programme','fisheries'),('Dairy livestock update','dairy'),
    ('GST notification','tax'),('Solar power projects','energy'),('Freight transport update','logistics'),
    ('Skill development and employment','skills'),('MSME manufacturing','msme'),
    ('Madhya Pradesh economy update','mp'),('Farmers receive crop advisory','agriculture')])
def test_sector_classification(title,category):
    assert category_for(title)==category

def test_rbi_date_provenance_and_url_restriction():
    feed=b'''<rss><channel><item><title>Bank credit update</title>
      <link>https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=123</link>
      <pubDate>Tue, 15 Dec 2026 19:20:00</pubDate></item></channel></rss>'''
    rows,_=ingest.parse_feed_report(feed,'2026-12-15T15:00:00Z','rbi')
    assert rows[0]['published_at']=='2026-12-15T13:50:00Z'
    assert rows[0]['publication_timezone_status']=='source_zone_unspecified_IST_assumed'
    assert rows[0]['source_language']=='en'
    assert ingest.normalized_date('Tue, 15 Dec 2026 19:20:00','pib-delhi') is None
    assert ingest.approved_article_url('https://www.rbi.org.in.evil.test/x','rbi') is None
    assert ingest.approved_article_url('https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=123','pib-delhi') is None

def test_dedup_and_geography_are_conservative():
    assert similar_title('Bank credit update','Bank credit update')
    assert not similar_title('Bank credit 10','Bank credit 20')
    assert geography('Madhya Pradesh agriculture','pib-delhi')=='madhya_pradesh'
    assert geography('Local announcement','pib-delhi')=='unspecified'

def test_transient_retries_respect_provider_delay(monkeypatch):
    calls=[];sleeps=[]
    def fetch(url):
        calls.append(url)
        if len(calls)==1:raise ingest.FeedError('http_503',2)
        return b'<rss/>',200
    monkeypatch.setattr(ingest,'_fetch_feed_once',fetch)
    monkeypatch.setattr(ingest.time,'sleep',sleeps.append)
    assert ingest.fetch_feed('approved')==(b'<rss/>',200)
    assert len(calls)==2 and sleeps==[2]
    for category,delay in [('http_429',None),('http_503',60)]:
        calls.clear();sleeps.clear()
        def rejected(url):
            calls.append(url);raise ingest.FeedError(category,delay)
        monkeypatch.setattr(ingest,'_fetch_feed_once',rejected)
        with pytest.raises(ingest.FeedError):ingest.fetch_feed('approved')
        assert len(calls)==1 and not sleeps
