"""Turn today's raw listings plus yesterday's data into today's listing list."""

from __future__ import annotations

import hashlib
import re
import statistics
from urllib.parse import urlparse
from datetime import date, timedelta

from crawler.models import Listing, RawListing, SourceId, SourceLink
from crawler.normalize import (
    clean_ward, find_district, fold, parse_area, parse_legal, parse_price, parse_type, scrub_phones,
)

CLOSED_RETENTION_DAYS = 60
# Outside these, the number is a typo or a placeholder rather than an asking price/area.
MIN_AREA, MAX_AREA = 5, 200_000  # m²
MIN_PRICE, MAX_PRICE = 50_000_000, 2_000_000_000_000  # VND
CARRIED = ("legal", "ward", "street", "lat", "lng", "direction", "bedrooms", "floors", "frontage", "detailed")


def listing_key(raw: RawListing) -> str:
    return hashlib.sha1(f"{raw.source}|{raw.source_id}".encode()).hexdigest()[:12]


def _street(address: str | None) -> str | None:
    """First part of the address when it names a street ('Đường Nguyễn Văn Linh')."""
    if not address:
        return None
    first = scrub_phones(address.split(",")[0]) or ""
    if re.match(r"\s*(phường|xã|thị trấn|quận|huyện|thành phố|tp\.?)\s", first, re.I):
        return None
    if re.search(r"\d", first):  # house numbers are too precise to publish
        first = re.sub(r"^\s*(số\s*)?[\d/]+[a-zA-Z]?\s*", "", first, flags=re.I)
        if re.search(r"\d", first):
            return None
    first = first.strip()
    return first if 2 < len(first) < 60 and find_district(first) is None else None


def normalize(raw: RawListing, today: date) -> Listing:
    area = raw.area_m2 or parse_area(raw.area_text)
    if area is not None and not (MIN_AREA <= area <= MAX_AREA):
        area = None  # placeholders such as 999999999 m²
    price = raw.price_vnd or parse_price(raw.price_text, area)
    if price is not None and not (MIN_PRICE <= price <= MAX_PRICE):
        price = None
    title = scrub_phones(raw.title) or raw.title
    per_m2 = int(price / area) if price and area and area >= 5 else None
    return Listing(
        id=listing_key(raw),
        title=title[:200],
        type=parse_type(raw.type_text, raw.title),
        price=price,
        area=area,
        pricePerM2=per_m2,
        # The URL often names the district ("ban-dat-quan-lien-chieu-da-nang").
        district=find_district(raw.district, raw.address, urlparse(raw.url).path.replace("-", " "), raw.title),
        ward=clean_ward(raw.ward),
        street=_street(raw.address),
        legal=parse_legal(raw.legal_text, raw.title, raw.text[:3000]),
        bedrooms=raw.bedrooms,
        floors=raw.floors,
        frontage=raw.frontage_m,
        roadWidth=raw.road_m,
        direction=raw.direction,
        detailed=raw.detailed,
        lat=round(raw.lat, 4) if raw.lat else None,  # ~10 m: enough for a map, not a doorstep
        lng=round(raw.lng, 4) if raw.lng else None,
        sources=[SourceLink(source=raw.source, url=raw.url)],
        postedAt=raw.posted_at,
        firstSeen=today,
        lastSeen=today,
        priceHistory=[(today, price)] if price else [],
    )


def merge(
    previous: list[Listing],
    crawled: dict[SourceId, list[RawListing] | None],
    today: date,
) -> list[Listing]:
    """`crawled[source] is None` means that source failed today: its listings stay as they were.
    A listing is closed when its source ran fine and no longer shows it."""
    failed = {s for s, raws in crawled.items() if raws is None}

    fresh: dict[str, Listing] = {}
    for raws in crawled.values():
        for raw in raws or []:
            item = normalize(raw, today)
            fresh.setdefault(item.id, item)

    result: dict[str, Listing] = {}
    for old in previous:
        new = fresh.pop(old.id, None)
        if new is not None:
            history = list(old.priceHistory)
            if new.price and (not history or history[-1][1] != new.price):
                history.append((today, new.price))
            # Detail fields are read once; listing pages do not repeat them.
            carried = {
                k: v for k, v in old.model_dump().items()
                if k in CARRIED and v not in (None, "unknown") and getattr(new, k) in (None, "unknown", False)
            }
            result[old.id] = new.model_copy(update={
                **carried,
                "firstSeen": old.firstSeen,
                "postedAt": new.postedAt or old.postedAt,
                "priceHistory": history[-20:],
            })
        elif old.status == "open" and old.sources[0].source in failed:
            result[old.id] = old
        elif old.status == "open":
            result[old.id] = old.model_copy(update={"status": "closed", "closedAt": today})
        elif old.closedAt and today - old.closedAt <= timedelta(days=CLOSED_RETENTION_DAYS):
            result[old.id] = old
    result.update(fresh)
    _mark_duplicates(result)
    return sorted(result.values(), key=lambda x: (x.status != "open", -x.firstSeen.toordinal(), x.id))


def _mark_duplicates(items: dict[str, Listing]) -> None:
    """The same property is often posted on several sites. When two open listings
    from different sources share type, district, area and price, the second one's
    link is added to the first and the second is dropped."""
    seen: dict[tuple, Listing] = {}
    for key in sorted(items, key=lambda k: (items[k].firstSeen, k)):
        item = items[key]
        if item.status != "open" or not item.price or not item.area:
            continue
        sig = (item.type, item.district, round(item.area), round(item.price / 10_000_000), fold(item.ward))
        first = seen.get(sig)
        if first is None:
            seen[sig] = item
            continue
        if {s.source for s in first.sources} & {s.source for s in item.sources}:
            continue  # same site twice: could be two different units in one project
        links = {(s.source, s.url): s for s in first.sources + item.sources}
        merged = first.model_copy(update={"sources": list(links.values())})
        items[first.id] = seen[sig] = merged
        del items[key]


def district_medians(items: list[Listing]) -> dict[str, int]:
    by: dict[str, list[int]] = {}
    for x in items:
        if x.status == "open" and x.pricePerM2 and x.district and x.type in ("nha", "dat"):
            by.setdefault(x.district, []).append(x.pricePerM2)
    return {d: int(statistics.median(v)) for d, v in sorted(by.items()) if len(v) >= 5}
