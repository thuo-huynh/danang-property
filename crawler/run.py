"""Daily entry point: crawl every source, merge with yesterday, write data/*.json.

    uv run python -m crawler.run                # all sources
    uv run python -m crawler.run --only muaban  # one source (others keep their data)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pydantic import TypeAdapter

from crawler.merge import district_medians, merge
from crawler.models import HistoryPoint, Listing, Meta, RawListing, SourceId, SourceStatus
from crawler.sources import ADAPTERS

log = logging.getLogger("crawler")

DATA = Path(os.environ.get("DATA_DIR", "data"))
ICT = timezone(timedelta(hours=7))
HISTORY_DAYS = 180
# A source returning far fewer listings than yesterday is more likely broken than
# a market crash: treat it as failed so its listings are not mass-closed.
MIN_RATIO = 0.3

_adapter = TypeAdapter(list[Listing])


def load_previous() -> tuple[list[Listing], Meta | None]:
    f, m = DATA / "listings.json", DATA / "meta.json"
    items = _adapter.validate_json(f.read_text()) if f.exists() else []
    meta = Meta.model_validate_json(m.read_text()) if m.exists() else None
    return items, meta


def write_json(name: str, payload: object) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str)
    (DATA / name).write_text(text + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", action="append", choices=list(ADAPTERS))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    now = datetime.now(ICT)
    today = now.date()
    previous, prev_meta = load_previous()
    prev_status = {s.id: s for s in prev_meta.sources} if prev_meta else {}
    prev_counts: dict[str, int] = {}
    for x in previous:
        if x.status == "open":
            src = x.sources[0].source
            prev_counts[src] = prev_counts.get(src, 0) + 1

    crawled: dict[SourceId, list[RawListing] | None] = {}
    statuses: list[SourceStatus] = []
    for source, adapter in ADAPTERS.items():
        old = prev_status.get(source)
        if args.only and source not in args.only:
            crawled[source] = None
            if old:
                statuses.append(old)
            continue
        error: str | None = None
        raws: list[RawListing] | None
        try:
            known = {x.sources[0].url for x in previous if x.detailed and x.sources[0].source == source}
            raws = adapter(known)
            expected = prev_counts.get(source, 0)
            if not raws:
                raise RuntimeError("no listings found")
            if expected >= 20 and len(raws) < expected * MIN_RATIO:
                raise RuntimeError(f"only {len(raws)} listings vs {expected} yesterday")
        except Exception as exc:  # noqa: BLE001 - one broken site must not stop the others
            log.exception("%s failed", source)
            raws, error = None, f"{type(exc).__name__}: {exc}"[:300]
        crawled[source] = raws
        statuses.append(SourceStatus(
            id=source,
            ok=raws is not None,
            lastRun=today,
            lastSuccess=today if raws is not None else (old.lastSuccess if old else None),
            count=len(raws) if raws is not None else prev_counts.get(source, 0),
            consecutiveFailures=0 if raws is not None else (old.consecutiveFailures + 1 if old else 1),
            error=error,
        ))

    if all(r is None for r in crawled.values()) and not args.only:
        log.error("every source failed; leaving data untouched")
        return 1

    items = merge(previous, crawled, today)
    open_items = [x for x in items if x.status == "open"]
    history = [h for h in (prev_meta.history if prev_meta else []) if h.date != today]
    history.append(HistoryPoint(
        date=today,
        open=len(open_items),
        new=sum(1 for x in open_items if x.firstSeen == today),
        closed=sum(1 for x in items if x.closedAt == today),
        medianPerM2=district_medians(items),
    ))
    history = sorted(history, key=lambda h: h.date)[-HISTORY_DAYS:]

    write_json("listings.json", [x.model_dump(mode="json", exclude_none=True) for x in items])
    write_json("meta.json", Meta(
        updatedAt=now.isoformat(timespec="minutes"),
        sources=statuses,
        history=history,
    ).model_dump(mode="json"))

    h = history[-1]
    log.info("open=%d new=%d closed today=%d", h.open, h.new, h.closed)
    for s in statuses:
        log.info("source %s ok=%s count=%d failures=%d %s", s.id, s.ok, s.count, s.consecutiveFailures, s.error or "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
