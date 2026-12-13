"""Run the source agents: fetch Semantic Scholar, arXiv and the curated feeds, keep what is new.

    python -m app.agents.monitoring.run_sources            # findings of the last 7 days
    python -m app.agents.monitoring.run_sources --days 14

A failing source is reported and skipped; the others still run. New findings go
to `.knowledge-radar/monitoring/runs/findings-<time>.jsonl` for the relevance
agent. The relevance agent remembers them in `seen.json` once it has assessed them,
so the next run skips them; a run that fails before that hands them on again.
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from app.agents.monitoring import feeds, semantic_scholar
from app.agents.monitoring.config import ConfigError, FeedConfig, SourcesConfig, load_sources_config
from app.agents.monitoring.findings import Finding, SeenStore, write_run
from app.backend.knowledge_radar.watchlist import gap_topics

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class CollectResult:
    findings: list[Finding]
    errors: list[str]
    # Undated items of a source fetched for the first time: remembered as seen,
    # not handed on, so a feed without dates does not deliver its whole archive.
    baseline: list[Finding] = field(default_factory=list)
    fetched_sources: list[str] = field(default_factory=list)


def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Whole words ("AI" does not match "maintain"); a trailing * matches a word start ("Daten*")."""
    if keyword.endswith("*"):
        return re.compile(rf"\b{re.escape(keyword[:-1])}", re.IGNORECASE)
    return re.compile(rf"\b{re.escape(keyword)}\b", re.IGNORECASE)


def _matches_any(finding: Finding, keywords: list[str]) -> bool:
    text = f"{finding.title} {finding.summary}"
    return any(_keyword_pattern(keyword).search(text) for keyword in keywords)


def _fetched(label: str, batch: list[Finding]) -> list[Finding]:
    log.info("%s: %d items", label, len(batch))
    return batch


def _failed(label: str, error: str) -> str:
    log.info("%s: failed", label)
    return error


def collect_findings(
    config: SourcesConfig,
    seen: SeenStore,
    *,
    since: date,
    today: date | None = None,
    fetch_arxiv: Callable[[feeds.ArxivQuery], list[Finding]] = feeds.fetch_arxiv,
    fetch_feed: Callable[[FeedConfig], list[Finding]] = feeds.fetch_feed,
    fetch_daily_papers: Callable[[date, int], list[Finding]] = feeds.fetch_daily_papers,
    fetch_scholar: Callable[[semantic_scholar.ScholarQuery], list[Finding]] = semantic_scholar.fetch_papers,
    watchlist: list[str] | None = None,
) -> CollectResult:
    """New findings published since `since`. Items without a date count as new,
    except on the first fetch of their source (see `CollectResult.baseline`).
    Semantic Scholar looks back further (`lookback_days`), since it indexes late;
    it comes first, so that a paper found there and on arXiv counts as peer-reviewed."""
    today = today or date.today()
    # Knowledge gaps from interview retros search like the curated phrases (watchlist.py).
    phrases = list(dict.fromkeys([*config.arxiv.queries, *(watchlist or [])]))
    # (source, findings, include_keywords, exclude_keywords, earliest publication date)
    batches: list[tuple[str, list[Finding], list[str], list[str], date]] = []
    errors: list[str] = []
    scholar = config.semantic_scholar
    if scholar.venues:
        scholar_since = min(since, today - timedelta(days=scholar.lookback_days))
        for number, phrase in enumerate(phrases, 1):
            query = semantic_scholar.ScholarQuery(phrase, scholar.venues, scholar_since, scholar.max_results_per_query)
            label = f"Semantic Scholar {number}/{len(phrases)} ({phrase})"
            try:
                batches.append((semantic_scholar.SOURCE_NAME, _fetched(label, fetch_scholar(query)), [], [], scholar_since))
            except Exception as exc:
                errors.append(_failed(label, f"Semantic Scholar ({phrase}): {exc}"))
    for number, phrase in enumerate(phrases, 1):
        query = feeds.ArxivQuery(phrase, config.arxiv.categories, config.arxiv.max_results_per_query)
        label = f"arXiv {number}/{len(phrases)} ({phrase})"
        try:
            batches.append(("arXiv", _fetched(label, fetch_arxiv(query)), [], [], since))
        except Exception as exc:  # network and parse errors of one source must not stop the run
            errors.append(_failed(label, f"arXiv ({phrase}): {exc}"))
    if config.daily_papers_top_per_day:
        # The API refuses days that have not ended in UTC (400 on 2026-11-01); today's
        # papers are still incomplete anyway, and the next run's window begins with today.
        day, last = since, today - timedelta(days=1)
        while day <= last:
            label = f"Hugging Face Daily Papers ({day})"
            try:
                batches.append(("Hugging Face Daily Papers", _fetched(label, fetch_daily_papers(day, config.daily_papers_top_per_day)), [], [], since))
            except Exception as exc:
                errors.append(_failed(label, f"{label}: {exc}"))
            day += timedelta(days=1)
    for feed in config.rss:
        try:
            batches.append((feed.name, _fetched(feed.name, fetch_feed(feed)), feed.include_keywords, feed.exclude_keywords, since))
        except Exception as exc:
            errors.append(_failed(feed.name, f"{feed.name}: {exc}"))

    findings: dict[str, Finding] = {}
    baseline: dict[str, Finding] = {}
    for source, batch, include, exclude, earliest in batches:
        for finding in batch:
            if finding.id in findings or finding.id in baseline or seen.contains(finding.id):
                continue
            if finding.published is None and not seen.knows_source(source):
                baseline[finding.id] = finding
                continue
            if finding.published is not None and finding.published < earliest:
                continue
            if (not include or _matches_any(finding, include)) and not _matches_any(finding, exclude):
                findings[finding.id] = finding
    return CollectResult(
        findings=list(findings.values()),
        errors=errors,
        baseline=list(baseline.values()),
        fetched_sources=sorted({batch[0] for batch in batches}),
    )


def local_config():
    from app.backend.knowledge_radar.config import load_local_config

    return load_local_config()


def public_entities():
    """The public graph's entities: gap topics may only be named by public entity names."""
    from app.backend.knowledge_radar.graph import DEFAULT_GRAPH_DIRECTORY, load_graph
    from app.backend.knowledge_radar.notes import configured_notes_directory, load_notes

    notes_directory = configured_notes_directory()
    return load_graph(DEFAULT_GRAPH_DIRECTORY, load_notes(notes_directory), notes_directory).entities


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--days", type=int, default=7, help="look back this many days (default 7)")
    parser.add_argument("--dry-run", action="store_true", help="print counts only; write nothing")
    args = parser.parse_args()

    try:
        config = load_sources_config()
    except ConfigError as exc:
        print(exc, file=sys.stderr)
        return 1
    # Progress per fetch and per retry wait, so that minutes of waiting for a
    # throttling source do not look like a hang (feeds.py, semantic_scholar.py).
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S", stream=sys.stdout)
    now = datetime.now().astimezone()
    seen = SeenStore()
    watchlist = gap_topics(local_config().private_repo_path, public_entities())
    if watchlist:
        print(f"Watchlist from interview retros: {', '.join(watchlist)}")
    result = collect_findings(config, seen, since=now.date() - timedelta(days=args.days), watchlist=watchlist)
    if not args.dry_run:
        path = write_run(result.findings, now)
        # Findings are remembered once the relevance agent has assessed them (relevance.py).
        seen.add(result.baseline, now)
        seen.add_sources(result.fetched_sources)
        seen.save()

    by_source: dict[str, int] = {}
    for finding in result.findings:
        by_source[finding.source] = by_source.get(finding.source, 0) + 1
    for source, count in sorted(by_source.items()):
        print(f"{count:4}  {source}")
    for error in result.errors:
        print(f"Error: {error}", file=sys.stderr)
    if result.baseline:
        print(f"{len(result.baseline)} undated items of newly added feeds remembered as seen")
    print(f"{len(result.findings)} new findings" + ("" if args.dry_run else f" -> {path}"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
