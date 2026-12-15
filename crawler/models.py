"""Data shapes shared by the crawler and written to data/*.json.

web/src/types.ts mirrors these models; keep the two in sync.

Privacy rule: nothing here may hold a phone number, a seller name or an
e-mail. Buyers contact the seller through the original listing (sources[].url).
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

SourceId = Literal["muaban", "alonhadat", "nhatot", "mogi", "homedy"]
PropertyType = Literal["nha", "can_ho", "dat", "biet_thu", "shophouse", "khac"]
# What the seller says about the papers. Not verified by anyone.
Legal = Literal["so_hong", "hdmb", "giay_tay", "cho_so", "khac", "unknown"]
Status = Literal["open", "closed"]


class RawListing(BaseModel):
    """What an adapter extracts from one listing, before normalisation."""

    source: SourceId
    url: str
    source_id: str
    title: str
    type_text: str | None = None
    price_text: str | None = None
    price_vnd: int | None = None
    area_text: str | None = None
    area_m2: float | None = None
    address: str | None = None
    district: str | None = None
    ward: str | None = None
    legal_text: str | None = None
    bedrooms: int | None = None
    floors: int | None = None
    frontage_m: float | None = None
    road_m: float | None = None
    direction: str | None = None
    lat: float | None = None
    lng: float | None = None
    posted_at: date | None = None
    detailed: bool = False  # detail page was read
    # Description text, used only to infer missing fields. Never written to disk.
    text: str = ""


class SourceLink(BaseModel):
    source: SourceId
    url: str


class Listing(BaseModel):
    id: str
    title: str
    type: PropertyType
    price: int | None = None  # VND
    area: float | None = None  # m²
    pricePerM2: int | None = None  # VND / m²
    district: str | None = None
    ward: str | None = None
    street: str | None = None
    legal: Legal
    bedrooms: int | None = None
    floors: int | None = None
    frontage: float | None = None
    roadWidth: float | None = None
    direction: str | None = None
    lat: float | None = None
    lng: float | None = None
    sources: list[SourceLink]
    postedAt: date | None = None
    firstSeen: date
    lastSeen: date
    status: Status = "open"
    closedAt: date | None = None
    detailed: bool = False  # detail page was read at least once
    # Price history: (date, VND) whenever the asking price changed.
    priceHistory: list[tuple[date, int]] = Field(default_factory=list)


class SourceStatus(BaseModel):
    id: SourceId
    ok: bool
    lastRun: date
    lastSuccess: date | None
    count: int
    consecutiveFailures: int = 0
    error: str | None = None


class HistoryPoint(BaseModel):
    date: date
    open: int
    new: int
    closed: int
    # Median asking price per m² of open listings by district, VND.
    medianPerM2: dict[str, int] = Field(default_factory=dict)


class Meta(BaseModel):
    updatedAt: str
    sources: list[SourceStatus]
    history: list[HistoryPoint]
