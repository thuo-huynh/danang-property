from pathlib import Path

from crawler.merge import normalize
from crawler.sources.sites import homedy_detail, homedy_page, mogi_detail, mogi_page, split_address

FIX = Path(__file__).parent / "fixtures"
TODAY = __import__("datetime").date(2026, 12, 15)


def read(name):
    return (FIX / name).read_text(encoding="utf-8")


def test_split_address():
    assert split_address("Đường Ngô Thì Nhậm, Phường Hòa Khánh Bắc, Quận Liên Chiểu, Đà Nẵng") == ("Hòa Khánh Bắc", "Liên Chiểu")


def test_mogi():
    items = mogi_page(read("mogi__list.html"))
    assert len(items) == 15
    first = items[0]
    assert first.source_id == "22759666"
    assert first.price_text == "3 tỷ 200 triệu"
    x = normalize(mogi_detail(first, read("mogi__detail.html")), TODAY)
    assert x.price == 3_200_000_000 and x.area == 95
    assert x.legal == "so_hong" and x.type == "dat"
    assert x.district == "Thanh Khê" and x.ward == "Thanh Khê Đông"
    assert x.street == "Điện Biên Phủ"
    assert x.frontage == 5.6 and x.detailed


def test_homedy():
    items = homedy_page(read("homedy__list.html"))
    assert len(items) == 18
    first = next(i for i in items if i.source_id == "3229340")
    x = normalize(first, TODAY)
    assert x.price == 2_580_000_000 and x.area == 63.3 and x.type == "can_ho"
    assert x.district == "Liên Chiểu" and x.ward == "Hòa Khánh Bắc"
    d = normalize(homedy_detail(first, read("homedy__detail.html")), TODAY)
    assert d.legal == "so_hong" and d.direction == "Tây-Nam"
    assert d.lat == 16.0759 and d.lng == 108.1472


def test_no_phone_numbers_in_output():
    import re
    for raw in mogi_page(read("mogi__list.html")) + homedy_page(read("homedy__list.html")):
        x = normalize(raw, TODAY)
        text = f"{x.title} {x.street}"
        assert not re.search(r"0\d{2}[\s.]?\d{3}[\s.]?\d{3,4}", text), text


def test_district_from_url():
    from crawler.models import RawListing
    raw = RawListing(source="homedy", url="https://homedy.com/ban-dat-quan-lien-chieu-da-nang/x-es1", source_id="1",
                     title="Bán đất đường Nguyễn Xí", address="Đường Nguyễn Xí")
    assert normalize(raw, TODAY).district == "Liên Chiểu"
