#!/usr/bin/env python3
"""Fetch stockanalysis.com overview/statistics/financial pages and price history.

Usage:
    python3 fetch_stock.py <slug> [--range 5Y] [--period Daily] [--outdir DIR]

Writes page_<name>.html files and <slug>_hist.json into --outdir (default ./).
Uses a Chrome User-Agent; retries with exponential backoff (<=3) on failure.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

PAGES = {
    "overview": "https://stockanalysis.com/stocks/{slug}/",
    "statistics": "https://stockanalysis.com/stocks/{slug}/statistics/",
    "financials": "https://stockanalysis.com/stocks/{slug}/financials/",
    "balance": "https://stockanalysis.com/stocks/{slug}/financials/balance-sheet/",
    "cashflow": "https://stockanalysis.com/stocks/{slug}/financials/cash-flow-statement/",
    "ratios": "https://stockanalysis.com/stocks/{slug}/financials/ratios/",
    "dividend": "https://stockanalysis.com/stocks/{slug}/dividend/",
    "forecast": "https://stockanalysis.com/stocks/{slug}/forecast/",
}


def fetch(url: str, retries: int = 3) -> bytes:
    """GET url with Chrome UA and exponential backoff; raise on final failure."""
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as err:  # noqa: BLE001
            last_err = err
            time.sleep(2**attempt)
    raise RuntimeError(f"failed after {retries} tries: {url}") from last_err


def main() -> int:
    """Fetch all stockanalysis pages plus history JSON for one slug."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("slug", help="lowercase ticker, e.g. vst")
    ap.add_argument("--range", default="5Y", help="history range: 1Y, 2Y, 5Y, 10Y, MAX")
    ap.add_argument("--period", default="Daily", help="Daily or Weekly")
    ap.add_argument("--outdir", default=".", help="output directory")
    args = ap.parse_args()

    slug = args.slug.lower().split(":")[-1]
    outdir = Path(args.outdir).expanduser()
    outdir.mkdir(parents=True, exist_ok=True)

    for name, tmpl in PAGES.items():
        url = tmpl.format(slug=slug)
        try:
            body = fetch(url)
            path = outdir / f"page_{name}.html"
            path.write_bytes(body)
            print(f"OK  {name:10s} {len(body):>8d} bytes -> {path}")
        except RuntimeError as err:
            print(f"ERR {name:10s} {err}", file=sys.stderr)
        time.sleep(1.0)

    hist_url = (
        f"https://stockanalysis.com/api/symbol/s/{slug}/history"
        f"?range={args.range}&period={args.period}"
    )
    try:
        data = json.loads(fetch(hist_url))
        if data.get("status") != 200:
            print(f"ERR history status={data.get('status')}", file=sys.stderr)
            return 1
        bars = data["data"]
        path = outdir / f"{slug}_hist.json"
        path.write_text(json.dumps(data))
        print(
            f"OK  history    {len(bars)} bars "
            f"{bars[-1]['t']} -> {bars[0]['t']} (newest-first) -> {path}"
        )
    except (RuntimeError, KeyError) as err:
        print(f"ERR history {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
