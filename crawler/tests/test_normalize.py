from datetime import date

import pytest

from crawler.merge import merge, normalize
from crawler.models import RawListing
from crawler.normalize import (
    find_district, parse_area, parse_legal, parse_price, parse_type, scrub_phones,
)


@pytest.mark.parametrize("text,area,expected", [
    ("3,5 tỷ", None, 3_500_000_000),
    ("3.5 tỷ", None, 3_500_000_000),
    ("2 tỷ 350 triệu", None, 2_350_000_000),
    ("850 triệu", None, 850_000_000),
    ("45 triệu/m²", 100, 4_500_000_000),
    ("45 triệu/m²", None, None),
    ("Thỏa thuận", None, None),
    ("Giá: 12 Tỷ", None, 12_000_000_000),
    ("3.200.000.000 đ", None, 3_200_000_000),
])
def test_price(text, area, expected):
    assert parse_price(text, area) == expected


@pytest.mark.parametrize("text,expected", [
    ("100 m²", 100), ("85,5m2", 85.5), ("5x20m", 100), ("5 x 18", 90), ("", None),
])
def test_area(text, expected):
    assert parse_area(text) == expected


def test_phone_scrub():
    assert scrub_phones("Bán nhà kiệt Hải Châu LH 0905.123.456") == "Bán nhà kiệt Hải Châu"
    assert scrub_phones("Đất nền 0935 123 456 giá rẻ") == "Đất nền giá rẻ"
    assert scrub_phones("Bán đất +84905123456") == "Bán đất"
    assert scrub_phones("Nhà 3 tầng 100m2 giá 3,5 tỷ") == "Nhà 3 tầng 100m2 giá 3,5 tỷ"


def test_legal_and_type():
    assert parse_legal("Đã có sổ hồng riêng") == "so_hong"
    assert parse_legal(None, "Đất đang chờ sổ") == "cho_so"
    assert parse_legal("Giấy tay") == "giay_tay"
    assert parse_legal("") == "unknown"
    assert parse_type("Căn hộ chung cư") == "can_ho"
    assert parse_type(None, "Bán lô đất nền Hòa Xuân") == "dat"
    assert parse_type(None, "Bán nhà 2 tầng kiệt ô tô") == "nha"
    assert find_district("Phường Hoà Cường, Quận Hải Châu, Đà Nẵng") == "Hải Châu"
    assert find_district("Hoa Vang") == "Hòa Vang"


def raw(**kw):
    base = dict(source="muaban", url="https://x/1", source_id="1", title="Bán nhà 0905123456",
                price_text="3 tỷ", area_text="100 m2", address="12 Lê Lợi, Thạch Thang, Hải Châu")
    base.update(kw)
    return RawListing(**base)


def test_normalize_hides_phone_and_house_number():
    item = normalize(raw(), date(2026, 12, 15))
    assert "0905" not in item.title
    assert item.street == "Lê Lợi"
    assert item.pricePerM2 == 30_000_000
    assert item.district == "Hải Châu"


def test_merge_closes_and_tracks_price():
    d1, d2, d3 = date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3)
    day1 = merge([], {"muaban": [raw()]}, d1)
    day2 = merge(day1, {"muaban": [raw(price_text="2,8 tỷ")]}, d2)
    assert day2[0].firstSeen == d1
    assert [p for _, p in day2[0].priceHistory] == [3_000_000_000, 2_800_000_000]
    kept = merge(day2, {"muaban": None}, d3)
    assert kept[0].status == "open"
    closed = merge(day2, {"muaban": [raw(source_id="2", url="https://x/2")]}, d3)
    assert {x.status for x in closed} == {"open", "closed"}


def test_cross_site_duplicates_merge():
    d = date(2026, 12, 1)
    out = merge([], {"muaban": [raw()], "alonhadat": [raw(source="alonhadat", url="https://y/9", source_id="9")]}, d)
    assert len(out) == 1 and len(out[0].sources) == 2


def test_placeholders_and_ward_as_street():
    x = normalize(raw(area_text="999999000 m2", address="Xã Hòa Khương, Hòa Vang"), date(2026, 12, 15))
    assert x.area is None and x.pricePerM2 is None and x.street is None
    assert normalize(raw(price_text="1 triệu"), date(2026, 12, 15)).price is None
