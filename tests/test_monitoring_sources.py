import gzip
import io
import json
import logging
import urllib.error
from datetime import date, datetime, timezone

import pytest

from app.agents.monitoring import run_sources
from app.agents.monitoring.config import ConfigError, load_sources_config
from app.agents.monitoring.feeds import (
    ArxivQuery,
    arxiv_query_url,
    ARXIV_RETRY_WAITS_SECONDS,
    decode_body,
    fetch_arxiv,
    fetch_with_retry,
    parse_arxiv,
    parse_daily_papers,
    parse_feed,
)
from app.agents.monitoring.findings import Finding, SeenStore, write_run
from app.agents.monitoring.run_sources import CollectResult, collect_findings

NOW = datetime(2026, 10, 10, 12, tzinfo=timezone.utc)

ARXIV_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2610.01234v2</id>
    <published>2026-10-08T17:59:00Z</published>
    <updated>2026-10-09T10:00:00Z</updated>
    <title>Graph-Based Retrieval
      for Long Documents</title>
    <summary>  We propose a retrieval method.  </summary>
    <author><name>Ada Lovelace</name></author>
    <author><name>Alan Turing</name></author>
    <arxiv:primary_category term="cs.CL"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2601.00001v1</id>
    <published>2026-01-02T00:00:00Z</published>
    <title>Old paper</title>
    <summary>Old.</summary>
    <author><name>Someone</name></author>
  </entry>
</feed>"""

RSS = """<?xml version="1.0"?>
<rss version="2.0"><channel><title>Lab blog</title>
  <item>
    <title>New model release</title>
    <link>https://example.org/post-1</link>
    <guid>post-1</guid>
    <pubDate>Thu, 08 Oct 2026 09:00:00 GMT</pubDate>
    <description>&lt;p&gt;We release a &lt;b&gt;new&lt;/b&gt; model.&lt;/p&gt;</description>
  </item>
  <item>
    <title>Old post</title>
    <link>https://example.org/post-0</link>
    <pubDate>Mon, 01 Jun 2026 09:00:00 GMT</pubDate>
  </item>
</channel></rss>"""

ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Blog</title>
  <entry>
    <title>Agents in practice</title>
    <link rel="alternate" href="https://example.org/agents"/>
    <id>tag:example.org,2026:agents</id>
    <updated>2026-10-09T08:00:00+02:00</updated>
    <summary>Notes on agents.</summary>
  </entry>
</feed>"""

RDF = """<?xml version="1.0"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns="http://purl.org/rss/1.0/"
         xmlns:dc="http://purl.org/dc/elements/1.1/">
  <item rdf:about="https://example.org/talk">
    <title>A talk</title>
    <link>https://example.org/talk</link>
    <dc:date>2026-10-07T10:00:00Z</dc:date>
  </item>
</rdf:RDF>"""

CONFIG = """
max_proposals_per_week: 10
arxiv:
  categories: [cs.CL, cs.IR]
  max_results_per_query: 20
  queries:
    - retrieval-augmented generation
    - knowledge graph
rss:
  - name: Lab blog
    url: https://example.org/feed.xml
    category: lab_blog
    source_kind: primary_research
  - name: Official journal
    url: https://example.org/oj.xml
    category: regulatory
    source_kind: primary_research
    include_keywords: [artificial intelligence, Daten]
  - name: Proceedings
    url: https://example.org/pmlr.xml
    category: conference
    source_kind: primary_research
    tier: peer_reviewed
"""


def write_config(tmp_path, text=CONFIG):
    path = tmp_path / "sources.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_config_is_loaded_with_defaults(tmp_path):
    config = load_sources_config(write_config(tmp_path))

    assert config.max_proposals_per_week == 10
    assert config.arxiv.queries == ["retrieval-augmented generation", "knowledge graph"]
    assert [feed.name for feed in config.rss] == ["Lab blog", "Official journal", "Proceedings"]
    assert config.rss[0].tier is None
    assert config.rss[1].include_keywords == ["artificial intelligence", "Daten"]


@pytest.mark.parametrize(
    "old, new, message",
    [
        ("category: lab_blog", "category: podcast", "category"),
        ("source_kind: primary_research", "source_kind: opinion", "source_kind"),
        ("tier: peer_reviewed", "tier: excellent", "tier"),
    ],
)
def test_config_rejects_unknown_values(tmp_path, old, new, message):
    with pytest.raises(ConfigError, match=message):
        load_sources_config(write_config(tmp_path, CONFIG.replace(old, new, 1)))


def test_arxiv_query_searches_title_and_abstract_within_categories():
    url = arxiv_query_url(ArxivQuery(phrase="knowledge graph", categories=["cs.CL", "cs.IR"], max_results=20))

    assert "search_query=" in url
    assert "%22knowledge+graph%22" in url
    assert "cat%3Acs.CL+OR+cat%3Acs.IR" in url
    assert "sortBy=submittedDate" in url and "max_results=20" in url


def test_arxiv_entries_become_preprint_findings_without_version():
    findings = parse_arxiv(ARXIV_ATOM, query="graph retrieval", fetched_at=NOW)

    assert findings[0].id == "arxiv:2610.01234"
    assert findings[0].url == "https://arxiv.org/abs/2610.01234"
    assert findings[0].title == "Graph-Based Retrieval for Long Documents"
    assert findings[0].summary == "We propose a retrieval method."
    assert findings[0].authors == ["Ada Lovelace", "Alan Turing"]
    assert findings[0].published == date(2026, 10, 8)
    assert (findings[0].tier, findings[0].source_kind) == ("preprint", "primary_research")
    assert findings[0].source == "arXiv"


@pytest.mark.parametrize("body", [RSS, ATOM, RDF])
def test_rss_atom_and_rdf_feeds_are_parsed(body):
    findings = parse_feed(body, feed_name="Feed", category="lab_blog", source_kind="primary_research", tier=None, fetched_at=NOW)

    assert findings and all(finding.url.startswith("https://example.org/") for finding in findings)
    assert all(finding.id.startswith("rss:") for finding in findings)
    assert findings[0].published is not None


def test_rss_descriptions_lose_their_html():
    finding = parse_feed(RSS, feed_name="Feed", category="lab_blog", source_kind="primary_research", tier=None, fetched_at=NOW)[0]

    assert finding.summary == "We release a new model."
    assert finding.published == date(2026, 10, 8)


def test_compressed_bodies_are_decoded():
    assert decode_body(gzip.compress(RSS.encode("utf-8"))) == RSS
    assert decode_body(RSS.encode("utf-8")) == RSS


def finding(identifier, published=date(2026, 10, 8), title="Title", source="Feed"):
    return Finding(
        id=identifier,
        source=source,
        category="lab_blog",
        url=f"https://example.org/{identifier}",
        title=title,
        summary="",
        published=published,
        authors=[],
        tier=None,
        source_kind="primary_research",
        fetched_at=NOW,
    )


def test_seen_store_remembers_findings_across_runs(tmp_path):
    store = SeenStore(tmp_path / "seen.json")
    store.add([finding("rss:a")], NOW)
    store.add_sources(["Feed"])
    store.save()

    reloaded = SeenStore(tmp_path / "seen.json")

    assert reloaded.contains("rss:a") and not reloaded.contains("rss:b")
    assert reloaded.knows_source("Feed") and not reloaded.knows_source("Other")
    assert json.loads((tmp_path / "seen.json").read_text(encoding="utf-8")) == {
        "sources": ["Feed"],
        "findings": {"rss:a": "2026-10-10"},
    }


def test_collect_findings_filters_old_seen_duplicate_and_off_topic_items(tmp_path):
    config = load_sources_config(write_config(tmp_path))
    seen = SeenStore(tmp_path / "seen.json")
    seen.add([finding("rss:seen")], NOW)

    def fetch_arxiv(query):
        return [finding("arxiv:1", source="arXiv"), finding("arxiv:old", published=date(2026, 9, 1), source="arXiv")]

    def fetch_feed(feed):
        if feed.name == "Official journal":
            return [
                finding("rss:sanctions", title="Restrictive measures concerning Sudan", source=feed.name),
                finding("rss:ai", title="Regulation on Artificial Intelligence", source=feed.name),
            ]
        return [finding("rss:seen", source=feed.name), finding("rss:new", source=feed.name)]

    result = collect_findings(config, seen, since=date(2026, 10, 3), fetch_arxiv=fetch_arxiv, fetch_feed=fetch_feed)

    assert sorted(f.id for f in result.findings) == ["arxiv:1", "rss:ai", "rss:new"]
    assert result.errors == []


def test_collect_findings_reports_failing_sources_and_continues(tmp_path, caplog):
    caplog.set_level(logging.INFO)
    config = load_sources_config(write_config(tmp_path))

    def fetch_feed(feed):
        if feed.name == "Lab blog":
            raise OSError("timeout")
        return []

    result = collect_findings(
        config, SeenStore(tmp_path / "seen.json"), since=date(2026, 10, 3), fetch_arxiv=lambda query: [], fetch_feed=fetch_feed
    )

    assert result.findings == []
    assert result.errors == ["Lab blog: timeout"]
    # Each fetch is reported as it happens, not only at the end of the step.
    assert "Lab blog: failed" in caplog.messages
    assert "Official journal: 0 items" in caplog.messages


def test_keywords_match_whole_words_or_marked_word_starts(tmp_path):
    config = load_sources_config(write_config(tmp_path, CONFIG.replace("[artificial intelligence, Daten]", "[AI, Daten*]")))

    def fetch_feed(feed):
        if feed.name != "Official journal":
            return []
        return [
            finding("rss:maintain", title="Rules to maintain stocks", source=feed.name),
            finding("rss:ai", title="Rules for AI systems", source=feed.name),
            finding("rss:daten", title="Gesetz zum Datenschutz", source=feed.name),
        ]

    result = collect_findings(
        config, SeenStore(tmp_path / "seen.json"), since=date(2026, 10, 3), fetch_arxiv=lambda query: [], fetch_feed=fetch_feed
    )

    assert sorted(f.id for f in result.findings) == ["rss:ai", "rss:daten"]


def test_undated_items_of_a_new_feed_become_the_baseline(tmp_path):
    config = load_sources_config(write_config(tmp_path))
    seen = SeenStore(tmp_path / "seen.json")

    def fetch_feed(feed):
        if feed.name == "Proceedings":
            return [finding("rss:volume-1", published=None, source=feed.name)]
        return []

    first = collect_findings(config, seen, since=date(2026, 10, 3), fetch_arxiv=lambda query: [], fetch_feed=fetch_feed)
    seen.add(first.baseline, NOW)
    seen.add_sources(first.fetched_sources)

    def fetch_feed_later(feed):
        if feed.name == "Proceedings":
            return [finding("rss:volume-1", published=None, source=feed.name), finding("rss:volume-2", published=None, source=feed.name)]
        return []

    second = collect_findings(config, seen, since=date(2026, 10, 3), fetch_arxiv=lambda query: [], fetch_feed=fetch_feed_later)

    assert first.findings == [] and [f.id for f in first.baseline] == ["rss:volume-1"]
    assert "Proceedings" in first.fetched_sources
    assert [f.id for f in second.findings] == ["rss:volume-2"]


def test_source_run_leaves_findings_unseen_until_the_relevance_agent_assessed_them(tmp_path, monkeypatch):
    # A crash between source run and relevance agent must not lose the findings.
    seen_path = tmp_path / "seen.json"
    result = CollectResult(
        findings=[finding("rss:new")],
        errors=[],
        baseline=[finding("rss:undated", published=None)],
        fetched_sources=["Lab blog"],
    )
    monkeypatch.setattr(run_sources, "load_sources_config", lambda: None)
    monkeypatch.setattr(run_sources, "collect_findings", lambda *args, **kwargs: result)
    monkeypatch.setattr(run_sources, "SeenStore", lambda: SeenStore(seen_path))
    monkeypatch.setattr(run_sources, "write_run", lambda findings, when: write_run(findings, when, tmp_path))
    monkeypatch.setattr(run_sources, "gap_topics", lambda *args: [])
    monkeypatch.setattr(run_sources, "local_config", lambda: type("Config", (), {"private_repo_path": None})())
    monkeypatch.setattr(run_sources, "public_entities", lambda: {})
    monkeypatch.setattr("sys.argv", ["run_sources"])

    assert run_sources.main() == 0

    seen = SeenStore(seen_path)
    assert not seen.contains("rss:new")
    assert seen.contains("rss:undated") and seen.knows_source("Lab blog")
    assert [json.loads(line)["id"] for line in next(tmp_path.glob("findings-*.jsonl")).read_text(encoding="utf-8").splitlines()] == ["rss:new"]


DAILY_PAPERS = json.dumps(
    [
        {"paper": {"id": "2610.00003", "title": "Low", "summary": "c", "upvotes": 3, "publishedAt": "2026-10-07T00:00:00.000Z", "authors": []}},
        {"paper": {"id": "2610.00001", "title": "Top", "summary": "a", "upvotes": 150, "publishedAt": "2026-10-07T00:00:00.000Z",
                   "authors": [{"name": "Ada Lovelace"}]}},
        {"paper": {"id": "2610.00002", "title": "Second", "summary": "b", "upvotes": 40, "publishedAt": "2026-10-06T00:00:00.000Z", "authors": []}},
    ]
)


def test_daily_papers_keep_the_most_upvoted_as_arxiv_findings():
    findings = parse_daily_papers(DAILY_PAPERS, top=2, fetched_at=NOW)

    assert [f.id for f in findings] == ["arxiv:2610.00001", "arxiv:2610.00002"]
    assert findings[0].upvotes == 150
    assert findings[0].source == "Hugging Face Daily Papers"
    assert findings[0].url == "https://arxiv.org/abs/2610.00001"
    assert findings[0].authors == ["Ada Lovelace"]
    assert (findings[0].tier, findings[0].published) == ("preprint", date(2026, 10, 7))


def test_daily_papers_are_fetched_for_every_finished_day_of_the_window(tmp_path):
    config = load_sources_config(write_config(tmp_path, "huggingface_daily_papers:\n  top_per_day: 2\n" + CONFIG))
    days = []

    def fetch_daily(day, top):
        days.append(day)
        return [finding(f"arxiv:{day}", published=day, source="Hugging Face Daily Papers")] if top == 2 else []

    result = collect_findings(
        config,
        SeenStore(tmp_path / "seen.json"),
        since=date(2026, 10, 8),
        today=date(2026, 10, 10),
        fetch_arxiv=lambda query: [],
        fetch_feed=lambda feed: [],
        fetch_daily_papers=fetch_daily,
    )

    assert days == [date(2026, 10, 8), date(2026, 10, 9)]
    assert len(result.findings) == 2


def test_exclude_keywords_drop_items(tmp_path):
    text = CONFIG.replace("    include_keywords: [artificial intelligence, Daten]", "    exclude_keywords: [Corrigendum]")
    config = load_sources_config(write_config(tmp_path, text))

    def fetch_feed(feed):
        if feed.name != "Official journal":
            return []
        return [
            finding("rss:fix", title="Corrigendum to Regulation (EU) 2024/1689", source=feed.name),
            finding("rss:act", title="Regulation on data", source=feed.name),
        ]

    result = collect_findings(
        config, SeenStore(tmp_path / "seen.json"), since=date(2026, 10, 3), fetch_arxiv=lambda query: [], fetch_feed=fetch_feed
    )

    assert [f.id for f in result.findings] == ["rss:act"]


YOUTUBE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
 <entry>
  <id>yt:video:abc123</id>
  <title>Building AI Assistants with On-Device Memory</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=abc123"/>
  <published>2026-10-07T15:15:01+00:00</published>
  <media:group>
   <media:title>Building AI Assistants with On-Device Memory</media:title>
   <media:description>How agents keep memory on the device.</media:description>
  </media:group>
 </entry>
</feed>"""


def test_youtube_channel_feeds_give_the_video_description():
    (video,) = parse_feed(
        YOUTUBE,
        feed_name="DeepLearning.AI (YouTube)",
        category="video",
        source_kind="secondary_commentary",
        tier=None,
        fetched_at=NOW,
    )

    assert video.url == "https://www.youtube.com/watch?v=abc123"
    assert video.summary == "How agents keep memory on the device."
    assert video.category == "video" and video.published == date(2026, 10, 7)


def _failing_fetch(code, failures):
    calls = []

    def fetch(url):
        calls.append(url)
        if len(calls) <= failures:
            raise urllib.error.HTTPError(url, code, "error", {}, io.BytesIO(b""))
        return "ok"

    return fetch, calls


def test_youtube_feeds_are_retried_after_a_404():
    fetch, calls = _failing_fetch(404, 2)
    waits = []
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=UC1"

    assert fetch_with_retry(url, fetch, sleep=waits.append) == "ok"
    assert len(calls) == 3 and waits == [10, 30]


def test_other_feeds_retry_busy_responses_but_not_a_404():
    fetch, calls = _failing_fetch(503, 1)
    assert fetch_with_retry("https://example.org/feed.xml", fetch, sleep=lambda seconds: None) == "ok"

    fetch, calls = _failing_fetch(404, 1)
    with pytest.raises(urllib.error.HTTPError):
        fetch_with_retry("https://example.org/feed.xml", fetch, sleep=lambda seconds: None)
    assert len(calls) == 1


def test_timeouts_are_retried_but_other_network_errors_are_not():
    calls = []

    def fetch(url):
        calls.append(url)
        if len(calls) == 1:
            raise TimeoutError("The read operation timed out")
        if len(calls) == 2:
            raise urllib.error.URLError(TimeoutError("timed out"))
        return "ok"

    assert fetch_with_retry("https://example.org/feed.xml", fetch, sleep=lambda seconds: None) == "ok"
    assert len(calls) == 3

    def refused(url):
        raise urllib.error.URLError(ConnectionRefusedError())

    with pytest.raises(urllib.error.URLError):
        fetch_with_retry("https://example.org/feed.xml", refused, sleep=lambda seconds: None)


def test_retry_waits_are_logged_so_a_long_wait_does_not_look_like_a_hang(caplog):
    caplog.set_level(logging.INFO)
    calls = []

    def fetch(url, timeout):
        calls.append(url)
        if len(calls) == 1:
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", {}, io.BytesIO(b""))
        return ARXIV_ATOM

    fetch_arxiv(ArxivQuery("LLM agents", ["cs.CL"], 5), fetch=fetch, sleep=lambda seconds: None)

    assert "export.arxiv.org: HTTP 429, retry 1 of 3 in 30 s" in caplog.messages


def test_arxiv_retries_throttling_with_long_waits():
    calls, waits = [], []

    def fetch(url, timeout):
        calls.append(url)
        if len(calls) == 1:
            raise TimeoutError("The read operation timed out")
        if len(calls) <= 3:
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", {}, io.BytesIO(b""))
        return ARXIV_ATOM

    findings = fetch_arxiv(ArxivQuery("LLM agents", ["cs.CL"], 5), fetch=fetch, sleep=waits.append)

    assert len(calls) == 4 and findings
    assert list(ARXIV_RETRY_WAITS_SECONDS) == [wait for wait in waits if wait > 3]
