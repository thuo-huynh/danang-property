"""Registered listing sites. Each adapter returns every open Đà Nẵng sale listing it finds,
or raises; run.py then keeps yesterday's data for that site."""

from __future__ import annotations

from collections.abc import Callable

from crawler.models import RawListing, SourceId

from crawler.sources.sites import crawl_homedy, crawl_mogi

# Each adapter gets the listing URLs it has already read a detail page for.
ADAPTERS: dict[SourceId, Callable[[set[str]], list[RawListing]]] = {
    "mogi": crawl_mogi,
    "homedy": crawl_homedy,
}
