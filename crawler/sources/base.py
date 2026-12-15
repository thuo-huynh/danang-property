"""Polite HTTP fetching and generic parsing helpers shared by every adapter."""

from __future__ import annotations

import json
import logging
import os
import re
import time
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)

USER_AGENT = "Mozilla/5.0 (compatible; danang-property-bot/0.1; personal listings dashboard)"
DELAY_SECONDS = float(os.environ.get("CRAWL_DELAY", "2"))
MAX_PER_SOURCE = int(os.environ.get("MAX_PER_SOURCE", "1500"))
SAMPLES_DIR = Path(os.environ["SAVE_SAMPLES"]) if os.environ.get("SAVE_SAMPLES") else None


class Fetcher:
    """One HTTP client per source: respects robots.txt and waits between requests."""

    def __init__(self, base_url: str, name: str):
        self.base_url = base_url
        self.name = name
        self.client = httpx.Client(
            headers={"User-Agent": USER_AGENT, "Accept-Language": "vi,en;q=0.8"},
            follow_redirects=True,
            timeout=30,
        )
        self.robots = RobotFileParser()
        self._last = 0.0
        self._samples = 0
        try:
            resp = self.client.get(urljoin(base_url, "/robots.txt"))
            self.robots.parse(resp.text.splitlines() if resp.status_code == 200 else [])
        except httpx.HTTPError:
            self.robots.parse([])

    def get(self, url: str, *, sample: bool = False) -> str | None:
        """Return the body, or None for a 404/410 (posting gone). Other errors raise."""
        if not self.robots.can_fetch(USER_AGENT, url):
            log.warning("robots.txt disallows %s", url)
            return None
        wait = DELAY_SECONDS - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        for attempt in range(3):
            self._last = time.monotonic()
            try:
                resp = self.client.get(url)
            except httpx.TransportError:
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
                continue
            if resp.status_code in (404, 410):
                return None
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            resp.raise_for_status()
            if sample:
                self._save_sample(url, resp.text)
            return resp.text
        return None

    def _save_sample(self, url: str, body: str) -> None:
        if not SAMPLES_DIR or self._samples >= 3:
            return
        SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
        name = re.sub(r"[^a-zA-Z0-9]+", "_", urlparse(url).path).strip("_")[:80] or "index"
        (SAMPLES_DIR / f"{self.name}__{name}.html").write_text(body, encoding="utf-8")
        self._samples += 1

    def close(self) -> None:
        self.client.close()


def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def find_links(html: str, base_url: str, pattern: str) -> list[str]:
    """Absolute, de-duplicated hrefs whose path matches `pattern`, in page order."""
    seen: dict[str, None] = {}
    for a in soup_of(html).find_all("a", href=True):
        url = urljoin(base_url, a["href"]).split("#")[0].split("?")[0]
        if re.search(pattern, urlparse(url).path):
            seen.setdefault(url.rstrip("/"), None)
    return list(seen)


def sitemap_urls(xml: str, pattern: str) -> list[str]:
    return [u for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml) if re.search(pattern, urlparse(u).path)]


def next_data(html: str) -> dict | None:
    """The JSON a Next.js page embeds in <script id="__NEXT_DATA__">, if any."""
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return None


def text_of(node) -> str:
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True)) if node else ""


def parse_vn_date(value: str | None, today: date | None = None) -> date | None:
    """'15/12/2026', '2026-12-15', 'Hôm nay', 'Hôm qua'."""
    if not value:
        return None
    today = today or date.today()
    v = value.strip().lower()
    if "hôm nay" in v or "hom nay" in v:
        return today
    if "hôm qua" in v or "hom qua" in v:
        return date.fromordinal(today.toordinal() - 1)
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", v)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", v)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None
