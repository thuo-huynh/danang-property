"""One adapter per listing site. Both allow crawling in robots.txt (checked 2026-12-15).

Listing pages give most fields. Detail pages (legal papers, coordinates) are
fetched only for listings not seen before, at most MAX_DETAILS per run, so the
daily run stays short; merge.py keeps the detail fields from earlier days.

Not used: batdongsan.com.vn (terms forbid copying/distributing its content),
nhatot.com (blocks automated clients with 403; do not evade).
"""

from __future__ import annotations

import html as html_lib
import logging
import os
import re
from collections.abc import Callable
from urllib.parse import urljoin

from crawler.models import RawListing
from crawler.normalize import parse_area, parse_float, parse_int
from crawler.sources.base import Fetcher, parse_vn_date, soup_of, text_of

log = logging.getLogger(__name__)

MAX_PAGES = int(os.environ.get("MAX_PAGES", "400"))
MAX_DETAILS = int(os.environ.get("MAX_DETAILS", "400"))


def split_address(address: str) -> tuple[str | None, str | None]:
    """'Đường X, Phường Y, Quận Z, Đà Nẵng' -> (ward, district)."""
    ward = district = None
    for part in re.split(r"\s*[,\-]\s*", address):
        p = part.strip()
        if re.match(r"(phường|xã|thị trấn)\s", p, re.I) and not ward:
            ward = re.sub(r"^(phường|xã|thị trấn)\s+", "", p, flags=re.I)
        elif re.match(r"(quận|huyện|thị xã|thành phố)\s", p, re.I) and not district and "Đà Nẵng" not in p:
            district = re.sub(r"^(quận|huyện|thị xã|thành phố)\s+", "", p, flags=re.I)
    return ward, district


def _type_from_url(url: str) -> str:
    m = re.search(r"/(?:[^/]+/)?((?:mua|ban)-[a-z-]+?)(?:-quan|-huyen|-da-nang|/|$)", url)
    return m.group(1).replace("-", " ") if m else ""


def _crawl(
    name: str,
    fetcher: Fetcher,
    sections: list[Callable[[int], str]],
    parse_page: Callable[[str], list[RawListing]],
    enrich: Callable[[RawListing, str], RawListing],
    known: set[str],
) -> list[RawListing]:
    found: dict[str, RawListing] = {}
    for page_url in sections:
        for page in range(1, MAX_PAGES + 1):
            html = fetcher.get(page_url(page), sample=page == 1 and not found)
            if not html:
                break
            items = [x for x in parse_page(html) if x.source_id not in found]
            if not items:
                break
            found.update((x.source_id, x) for x in items)
    details = 0
    for sid, item in found.items():
        if item.url in known or details >= MAX_DETAILS:
            continue
        details += 1
        html = fetcher.get(item.url, sample=details <= 2)
        if html:
            try:
                found[sid] = enrich(item, html)
            except Exception:  # noqa: BLE001 - keep the listing-page data
                log.exception("%s: detail parse failed for %s", name, item.url)
    log.info("%s: %d listings, %d detail pages fetched", name, len(found), details)
    return list(found.values())


# --- Mogi -------------------------------------------------------------------
# Listing: https://mogi.vn/da-nang/mua-nha-dat?cp=N (15 per page)
# Detail:  https://mogi.vn/<quan>/<loai>/<slug>-id<digits>

MOGI = "https://mogi.vn"


def mogi_page(html: str) -> list[RawListing]:
    out = []
    for li in soup_of(html).select("ul.props > li"):
        a = li.select_one("a.link-overlay[href]")
        if not a:
            continue
        url = urljoin(MOGI, a["href"])
        m = re.search(r"-id(\d+)$", url)
        if not m:
            continue
        attrs = [text_of(x) for x in li.select(".prop-attr li")]
        address = text_of(li.select_one(".prop-addr"))
        _, district = split_address(address)
        bedrooms = next((parse_int(x) for x in attrs if "PN" in x), None)
        out.append(RawListing(
            source="mogi",
            url=url,
            source_id=m.group(1),
            title=text_of(li.select_one(".prop-title")),
            type_text=_type_from_url(url),
            price_text=text_of(li.select_one(".price")),
            area_text=next((x for x in attrs if "m" in x and "PN" not in x and "WC" not in x), None),
            address=address,
            district=district,
            bedrooms=bedrooms or None,
            posted_at=parse_vn_date(text_of(li.select_one(".prop-created"))),
        ))
    return out


def mogi_detail(item: RawListing, html: str) -> RawListing:
    soup = soup_of(html)
    attrs = {}
    for row in soup.select(".info-attr"):
        spans = row.find_all("span")
        if len(spans) >= 2:
            attrs[text_of(spans[0])] = text_of(spans[1])
    address = text_of(soup.select_one(".address")) or item.address
    ward, district = split_address(address or "")
    area_text = attrs.get("Diện tích đất") or attrs.get("Diện tích sử dụng") or item.area_text
    size = re.search(r"\((\d+(?:[.,]\d+)?)\s*x", area_text or "")
    body = soup.select_one(".info-content-body")
    return item.model_copy(update={
        "detailed": True,
        "address": address,
        "ward": ward,
        "district": district or item.district,
        "area_text": area_text,
        "area_m2": parse_area(area_text),
        "price_text": text_of(soup.select_one(".price")) or item.price_text,
        "legal_text": attrs.get("Pháp lý"),
        "bedrooms": parse_int(attrs.get("Phòng ngủ")) or item.bedrooms,
        "frontage_m": parse_float(size.group(1)) if size else None,
        "posted_at": parse_vn_date(attrs.get("Ngày đăng")) or item.posted_at,
        "text": text_of(body)[:4000],
    })


def crawl_mogi(known: set[str]) -> list[RawListing]:
    f = Fetcher(MOGI, "mogi")
    try:
        return _crawl(
            "mogi", f,
            [lambda p: f"{MOGI}/da-nang/mua-nha-dat" + (f"?cp={p}" if p > 1 else "")],
            mogi_page, mogi_detail, known,
        )
    finally:
        f.close()


# --- Homedy -----------------------------------------------------------------
# Listing: https://homedy.com/ban-nha-dat-<quan>-da-nang/pN (18 per page). The
# city-wide list stops at page 200 (3,600 listings), so crawl district by district.
# Detail:  https://homedy.com/<ban-loai-quan>/<slug>-es<digits>

HOMEDY = "https://homedy.com"


def homedy_page(html: str) -> list[RawListing]:
    out = []
    for card in soup_of(html).select("div.product-item"):
        a = card.select_one(".product-content h3 a[href]")
        if not a:
            continue
        url = urljoin(HOMEDY, a["href"])
        m = re.search(r"-es(\d+)$", url)
        if not m:
            continue
        addr_tag = card.select_one("li.address")
        address = html_lib.unescape(addr_tag.get("title") or text_of(addr_tag)) if addr_tag else ""
        ward, district = split_address(address)
        out.append(RawListing(
            source="homedy",
            url=url,
            source_id=m.group(1),
            title=html_lib.unescape(a.get("title") or text_of(a)),
            type_text=_type_from_url(url),
            price_text=text_of(card.select_one(".price")),
            area_text=text_of(card.select_one(".acreage")),
            address=address,
            ward=ward,
            district=district,
            posted_at=parse_vn_date(text_of(card.select_one(".time"))),
            text=text_of(card.select_one(".description")),
        ))
    return out


def homedy_detail(item: RawListing, html: str) -> RawListing:
    soup = soup_of(html)
    attrs = {}
    for row in soup.select(".product-attributes--item"):
        parts = [text_of(x) for x in row.find_all(recursive=False)] or [text_of(row)]
        if len(parts) >= 2:
            attrs[parts[0]] = parts[-1]
    lat = re.search(r"_latitude\s*=\s*Number\(([\d.]+)\)", html)
    lng = re.search(r"_longtitude\s*=\s*Number\(([\d.]+)\)", html)
    addr = soup.select_one(".p-info-address")
    address = text_of(addr) if addr else item.address
    ward, district = split_address(address or "")
    body = soup.select_one("#readmore") or soup.select_one(".description")
    posted = None
    for box in soup.select(".product-info > div"):
        ps = box.find_all("p")
        if len(ps) >= 2 and "Ngày đăng" in text_of(ps[0]):
            posted = parse_vn_date(text_of(ps[1]))
    lat_v = float(lat.group(1)) if lat else None
    lng_v = float(lng.group(1)) if lng else None
    if lat_v is not None and not (15.0 < lat_v < 16.7 and 107.0 < (lng_v or 0) < 109.0):
        lat_v = lng_v = None  # default/placeholder coordinates, not in Đà Nẵng
    return item.model_copy(update={
        "detailed": True,
        "address": address,
        "ward": ward or item.ward,
        "district": district or item.district,
        "legal_text": attrs.get("Tình trạng pháp lý"),
        "type_text": attrs.get("Loại hình") or item.type_text,
        "direction": attrs.get("Hướng nhà"),
        "bedrooms": parse_int(attrs.get("Phòng ngủ")),
        "lat": lat_v,
        "lng": lng_v,
        "posted_at": posted or item.posted_at,
        "text": text_of(body)[:4000],
    })


HOMEDY_AREAS = [
    "quan-hai-chau", "quan-thanh-khe", "quan-son-tra", "quan-ngu-hanh-son", "quan-lien-chieu",
    "quan-cam-le", "huyen-hoa-vang",
]


def _homedy_section(slug: str) -> Callable[[int], str]:
    return lambda p: f"{HOMEDY}/ban-nha-dat-{slug}-da-nang" + (f"/p{p}" if p > 1 else "")


def crawl_homedy(known: set[str]) -> list[RawListing]:
    f = Fetcher(HOMEDY, "homedy")
    try:
        return _crawl(
            "homedy", f,
            [_homedy_section(slug) for slug in HOMEDY_AREAS],
            homedy_page, homedy_detail, known,
        )
    finally:
        f.close()
