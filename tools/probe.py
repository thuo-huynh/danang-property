"""One-off: fetch robots.txt + one listing page (+ first detail page) per candidate site
into probe/, so parsers can be written against real HTML. Run from GitHub Actions."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx

UA = "Mozilla/5.0 (compatible; danang-property-bot/0.1; personal listings dashboard)"
CANDIDATES = {
    "muaban": ("https://muaban.net", "/bat-dong-san/ban-nha-dat-da-nang", r"-id\d+"),
    "alonhadat": ("https://alonhadat.com.vn", "/nha-dat/can-ban/da-nang/nha-dat.html", r"\.html$"),
    "chotot": ("https://www.nhatot.com", "/mua-ban-bat-dong-san-da-nang", r"/\d+\.htm$"),
    "mogi": ("https://mogi.vn", "/da-nang/mua-nha-dat", r"-id\d+$"),
    "homedy": ("https://homedy.com", "/ban-nha-dat-da-nang", r"-es\d+$"),
    "batdongsan_robots_only": ("https://batdongsan.com.vn", None, None),
}

out = Path(sys.argv[1] if len(sys.argv) > 1 else "probe")
out.mkdir(exist_ok=True)
client = httpx.Client(headers={"User-Agent": UA, "Accept-Language": "vi,en;q=0.8"}, follow_redirects=True, timeout=30)
report = []
for name, (base, path, detail_re) in CANDIDATES.items():
    try:
        r = client.get(base + "/robots.txt")
        (out / f"{name}__robots.txt").write_text(r.text[:20000])
        report.append(f"{name} robots {r.status_code}")
        if not path:
            continue
        r = client.get(base + path)
        (out / f"{name}__list.html").write_text(r.text)
        report.append(f"{name} list {r.status_code} {len(r.text)}B final={r.url}")
        links = []
        for href in re.findall(r'href="([^"#]+)"', r.text):
            u = urljoin(str(r.url), href)
            if urlparse(u).netloc.endswith(urlparse(base).netloc.replace("www.", "")) and re.search(detail_re, urlparse(u).path):
                links.append(u)
        links = list(dict.fromkeys(links))
        report.append(f"{name} detail links {len(links)} e.g. {links[:3]}")
        if links:
            d = client.get(links[0])
            (out / f"{name}__detail.html").write_text(d.text)
            report.append(f"{name} detail {d.status_code} {len(d.text)}B {links[0]}")
    except Exception as exc:  # noqa: BLE001
        report.append(f"{name} ERROR {type(exc).__name__}: {exc}")
(out / "REPORT.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
