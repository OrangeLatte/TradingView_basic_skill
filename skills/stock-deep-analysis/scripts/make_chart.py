#!/usr/bin/env python3
"""Render a price + SMA + volume chart from fetch_stock.py history JSON.

Fallback when TradingView Desktop screenshots are unavailable.
Input: the `<slug>_hist_5y.json` produced by fetch_stock.py
(keys per bar: t=ISO date, o/h/l/c, v=volume, a=adjusted close, ch=day %;
bars are newest-first). Output: a PNG (two stacked panels).

Usage:
    python3 make_chart.py DATA/vst_hist_5y.json -o vst_chart.png --title "VST (NYSE) daily"
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402


def load_bars(path: Path) -> pd.DataFrame:
    """Load history JSON into an oldest-first DataFrame indexed by date."""
    raw = json.loads(path.read_text())
    bars = raw["data"] if isinstance(raw, dict) and "data" in raw else raw
    df = pd.DataFrame(bars)
    df["date"] = pd.to_datetime(df["t"])
    df = df.sort_values("date").set_index("date")
    df["sma50"] = df["c"].rolling(50).mean()
    df["sma200"] = df["c"].rolling(200).mean()
    return df


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("hist", type=Path, help="History JSON from fetch_stock.py")
    ap.add_argument("-o", "--out", type=Path, default=Path("chart.png"))
    ap.add_argument("--title", default="", help="Chart title")
    ap.add_argument(
        "--years",
        type=float,
        default=0,
        help="Only plot the last N years (0 = all)",
    )
    args = ap.parse_args()

    df = load_bars(args.hist)
    if args.years > 0:
        df = df[df.index >= df.index.max() - pd.DateOffset(years=args.years)]

    fig, (ax1, ax2) = plt.subplots(
        2,
        1,
        figsize=(12, 7),
        sharex=True,
        gridspec_kw={"height_ratios": [3, 1]},
    )
    ax1.plot(df.index, df["c"], lw=1.1, color="#1f77b4", label="Close")
    ax1.plot(df.index, df["sma50"], lw=1.0, color="#ff7f0e", label="SMA 50")
    ax1.plot(df.index, df["sma200"], lw=1.0, color="#d62728", label="SMA 200")
    last = df["c"].iloc[-1]
    ax1.annotate(
        f"{last:,.2f}",
        xy=(df.index[-1], last),
        xytext=(6, 0),
        textcoords="offset points",
        va="center",
        fontsize=9,
        color="#1f77b4",
    )
    ax1.set_ylabel("Price")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(alpha=0.3)
    if args.title:
        ax1.set_title(args.title)

    colors = ["#2ca02c" if ch >= 0 else "#d62728" for ch in df["ch"].fillna(0)]
    ax2.bar(df.index, df["v"], width=1.0, color=colors, alpha=0.7)
    ax2.set_ylabel("Volume")
    ax2.grid(alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax2.xaxis.set_major_locator(mdates.AutoDateLocator())

    fig.tight_layout()
    fig.savefig(args.out, dpi=150)
    print(f"wrote {args.out} ({len(df)} bars, {df.index.min():%Y-%m-%d} → {df.index.max():%Y-%m-%d})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
