"""Turn Vietnamese listing text into numbers and categories."""

from __future__ import annotations

import re
import unicodedata

from crawler.models import Legal, PropertyType

TY = 1_000_000_000
TRIEU = 1_000_000


def fold(text: str | None) -> str:
    """Lowercase, no Vietnamese accents: 'Sổ Đỏ' -> 'so do'."""
    if not text:
        return ""
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text.lower()).strip()


# --- Phone numbers: never stored -----------------------------------------------
_PHONE = re.compile(r"(?:\+?84|0)(?:[\s.\-]?\d){8,10}\b|\b\d{3,4}[\s.]\d{3}[\s.]\d{3,4}\b")


def scrub_phones(text: str | None) -> str | None:
    """Remove phone numbers (sellers often put them in titles)."""
    if text is None:
        return None
    cleaned = _PHONE.sub("", text)
    cleaned = re.sub(r"\b(lh|liên hệ|lien he|call|zalo|sđt|sdt|đt|dt)\s*[:.]?\s*(?=$|[,;|\-–])", "", cleaned, flags=re.I)
    return re.sub(r"\s{2,}", " ", cleaned).strip(" -–,;:|")


# --- Price --------------------------------------------------------------------
_NUM = r"(\d+(?:[.,]\d+)?)"


def _num(s: str) -> float:
    # "3,5" and "3.5" are both 3.5; "1.250" (thousands) only appears with "triệu".
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        return float(s.replace(".", ""))
    return float(s.replace(",", "."))


def parse_price(text: str | None, area_m2: float | None = None) -> int | None:
    """'3,5 tỷ' -> 3_500_000_000; '2 tỷ 350 triệu'; '45 triệu/m²' needs the area.
    'Thỏa thuận' / 'Liên hệ' -> None."""
    t = fold(text)
    if not t or "thoa thuan" in t or "lien he" in t:
        return None
    per_m2 = bool(re.search(r"/\s*m(2|²)|/m\b", t))
    value = 0.0
    m = re.search(_NUM + r"\s*ty(?:\s*" + _NUM + r"(?:\s*trieu)?)?", t)
    if m:
        value = _num(m.group(1)) * TY
        if m.group(2):
            rest = _num(m.group(2))
            value += rest * TRIEU if rest >= 1 else 0
    else:
        m = re.search(_NUM + r"\s*trieu", t)
        if m:
            value = _num(m.group(1)) * TRIEU
        else:
            m = re.search(r"(\d[\d.,]{6,})\s*(d|vnd|dong)?\b", t)
            if m:
                value = float(re.sub(r"[.,]", "", m.group(1)))
    if not value:
        return None
    if per_m2:
        if not area_m2:
            return None
        value *= area_m2
    return int(round(value))


# --- Area ---------------------------------------------------------------------
def parse_area(text: str | None) -> float | None:
    t = fold(text)
    if not t:
        return None
    m = re.search(_NUM + r"\s*(m\s?2|m²|met vuong)", t.replace("m^2", "m2"))
    if m:
        return _num(m.group(1))
    m = re.search(_NUM + r"\s*m?\s*x\s*" + _NUM, t)
    if m:
        return round(_num(m.group(1)) * _num(m.group(2)), 1)
    m = re.fullmatch(_NUM, t)
    return _num(m.group(1)) if m else None


def parse_float(text: str | None) -> float | None:
    m = re.search(_NUM, text or "")
    return _num(m.group(1)) if m else None


def parse_int(text: str | None) -> int | None:
    m = re.search(r"\d+", text or "")
    return int(m.group(0)) if m else None


# --- Legal status (as the seller states it) -----------------------------------
def parse_legal(*texts: str | None) -> Legal:
    for text in texts:
        t = fold(text)
        if not t:
            continue
        if re.search(r"cho so|dang lam so|sap co so|cho cap so", t):
            return "cho_so"
        if re.search(r"so hong|so do|co so|so rieng|so chinh chu|so san|giay chung nhan|gcn", t):
            return "so_hong"
        if re.search(r"hop dong mua ban|hdmb|hd mua ban", t):
            return "hdmb"
        if re.search(r"giay tay|vi bang", t):
            return "giay_tay"
    return "unknown"


# --- Property type --------------------------------------------------------------
def parse_type(*texts: str | None) -> PropertyType:
    for text in texts:
        t = fold(text)
        if not t:
            continue
        if re.search(r"can ho|chung cu|condotel|penthouse|duplex", t):
            return "can_ho"
        if "biet thu" in t or "villa" in t:
            return "biet_thu"
        if "shophouse" in t or "nha pho thuong mai" in t:
            return "shophouse"
        if re.search(r"\bnha\b", t):
            return "nha"
        if re.search(r"\bdat\b|dat nen|lo dat|dat tho cu", t):
            return "dat"
    return "khac"


# --- Location -----------------------------------------------------------------
# Đà Nẵng merged with Quảng Nam on 2025-07-01 and districts were abolished, but
# listings and buyers still use the old district names, so those are the filter.
DISTRICTS = [
    "Hải Châu", "Thanh Khê", "Sơn Trà", "Ngũ Hành Sơn", "Liên Chiểu", "Cẩm Lệ", "Hòa Vang",
    "Hội An", "Điện Bàn", "Duy Xuyên", "Đại Lộc", "Thăng Bình", "Tam Kỳ", "Núi Thành",
    "Quế Sơn", "Phú Ninh",
]
_DISTRICT_FOLDED = {fold(d): d for d in DISTRICTS}
# Some sites write "Hoà Vang" / "Hoa Vang"; fold() handles accents and spacing.


def find_district(*texts: str | None) -> str | None:
    for text in texts:
        t = fold(text)
        for key, name in _DISTRICT_FOLDED.items():
            if re.search(r"\b" + re.escape(key) + r"\b", t):
                return name
    return None


def clean_ward(text: str | None) -> str | None:
    if not text:
        return None
    w = re.sub(r"^(phường|xã|p\.|x\.)\s*", "", text.strip(), flags=re.I)
    return w.strip() or None
