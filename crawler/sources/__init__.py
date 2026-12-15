"""Registered listing sites. Each adapter returns every open Đà Nẵng sale listing it finds,
or raises; run.py then keeps yesterday's data for that site."""

from __future__ import annotations

from collections.abc import Callable

from crawler.models import RawListing, SourceId

ADAPTERS: dict[SourceId, Callable[[], list[RawListing]]] = {}
