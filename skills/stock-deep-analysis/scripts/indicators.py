#!/usr/bin/env python3
"""Compute technical indicators from OHLCV history JSON (stockanalysis format).

Input: {"status":200, "data":[{"t":unix,"o":..,"h":..,"l":..,"c":..,"v":..}, ...]} newest-first.
Output: JSON with trend/momentum/volatility/flow stats + last-30-day snapshot.
"""

from __future__ import annotations

import argparse
import json
import math

import numpy as np
import pandas as pd


def load_bars(path: str) -> pd.DataFrame:
    with open(path) as f:
        raw = json.load(f)
    bars = raw["data"] if isinstance(raw, dict) else raw
    df = pd.DataFrame(bars)
    df = df.iloc[::-1].reset_index(drop=True)
    sample = df["t"].iloc[0]
    if isinstance(sample, str) and "-" in sample:
        df["date"] = pd.to_datetime(df["t"])
    else:
        df["date"] = pd.to_datetime(df["t"], unit="s")
    df = df.set_index("date")
    return df[["o", "h", "l", "c", "v"]].astype(float)


def pct(df: pd.DataFrame, n: int) -> float | None:
    if len(df) <= n:
        return None
    return round((df["c"].iloc[-1] / df["c"].iloc[-1 - n] - 1) * 100, 2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("hist", help="history json path")
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()

    df = load_bars(args.hist)
    c, h, l, v = df["c"], df["h"], df["l"], df["v"]
    last = float(c.iloc[-1])

    for n in (20, 50, 100, 200):
        df[f"sma{n}"] = c.rolling(n).mean()
    df["ema12"] = c.ewm(span=12, adjust=False).mean()
    df["ema26"] = c.ewm(span=26, adjust=False).mean()

    delta = c.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = gain / loss
    df["rsi14"] = 100 - 100 / (1 + rs)

    macd = df["ema12"] - df["ema26"]
    signal = macd.ewm(span=9, adjust=False).mean()
    hist = macd - signal

    mid = df["sma20"]
    std = c.rolling(20).std()
    upper, lower = mid + 2 * std, mid - 2 * std
    pctb = (last - float(lower.iloc[-1])) / (float(upper.iloc[-1]) - float(lower.iloc[-1]))

    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr14 = tr.ewm(alpha=1 / 14, adjust=False).mean()

    lr = np.log(c / c.shift())
    vol20 = float(lr.tail(20).std()) * math.sqrt(252) * 100
    vol60 = float(lr.tail(60).std()) * math.sqrt(252) * 100

    direction = np.sign(c.diff()).fillna(0)
    obv = (direction * v).cumsum()
    o20 = obv.iloc[-20:].to_numpy()
    x20 = np.arange(len(o20)) - o20.mean()
    slope = (o20 - obv.iloc[-20:].mean()) @ x20 / (x20 @ x20)
    obv_slope_pct = slope / abs(obv.iloc[-20:].mean()) * 100 if obv.iloc[-20:].mean() != 0 else None

    rel_vol = float(v.iloc[-1]) / float(v.tail(20).mean())
    peak = c.cummax()
    drawdown_now = (last / float(peak.iloc[-1]) - 1) * 100
    dd_1y = (c.tail(252) / peak.tail(252) - 1).min() * 100

    w52 = c.tail(252)
    hi52, lo52 = float(w52.max()), float(w52.min())
    pos_above_low = (last / lo52 - 1) * 100

    yr = df.index[-1].year
    ytd = (last / float(c[df.index.year == yr].iloc[0]) - 1) * 100 if (df.index.year == yr).sum() > 1 else None

    snapshot = []
    for d, row in df.tail(30).iterrows():
        snapshot.append(
            {
                "date": str(d.date()),
                "close": round(row["c"], 2),
                "chg_pct": round((row["c"] / df["c"].shift(1).loc[d] - 1) * 100, 2),
                "vol": int(row["v"]),
                "rsi14": round(row["rsi14"], 1) if not math.isnan(row["rsi14"]) else None,
            }
        )

    out = {
        "asof": str(df.index[-1].date()),
        "close": round(last, 2),
        "bars": len(df),
        "returns_pct": {"1d": pct(df, 1), "5d": pct(df, 5), "20d": pct(df, 20), "60d": pct(df, 60), "1y": pct(df, 252), "ytd": round(ytd, 2) if ytd is not None else None},
        "52w": {"high": round(hi52, 2), "low": round(lo52, 2), "close": round(float(w52.iloc[-1]), 2), "pct_above_low": round(pos_above_low, 2)},
        "drawdown_pct_now": round(drawdown_now, 2),
        "max_dd_1y_pct": round(float(dd_1y), 2),
        "sma": {n: (round(float(df[f"sma{n}"].iloc[-1]), 2) if not math.isnan(df[f"sma{n}"].iloc[-1]) else None) for n in (20, 50, 100, 200)},
        "ema": {"ema12": round(float(df["ema12"].iloc[-1]), 2), "ema26": round(float(df["ema26"].iloc[-1]), 2)},
        "rsi14": round(float(df["rsi14"].iloc[-1]), 1),
        "macd": {"macd": round(float(macd.iloc[-1]), 2), "signal": round(float(signal.iloc[-1]), 2), "hist": round(float(hist.iloc[-1]), 2), "hist_3bars_ago": round(float(hist.iloc[-4]), 2), "hist_widening": bool(abs(hist.iloc[-1]) > abs(hist.iloc[-4]))},
        "bollinger": {"upper": round(float(upper.iloc[-1]), 2), "mid": round(float(mid.iloc[-1]), 2), "lower": round(float(lower.iloc[-1]), 2), "pctB": round(pctb, 3)},
        "atr14": round(float(atr14.iloc[-1]), 2),
        "atr_pct_of_close": round(float(atr14.iloc[-1]) / last * 100, 2),
        "realized_vol_ann_pct": {"20d": round(vol20, 1), "60d": round(vol60, 1)},
        "volume": {"last": int(v.iloc[-1]), "avg20": int(v.tail(20).mean()), "rel_vol": round(rel_vol, 2)},
        "obv_slope_20d_pct": round(float(obv_slope_pct), 1) if obv_slope_pct is not None else None,
        "up_days_last_20": int((c.tail(20).diff() > 0).sum()),
        "snapshot_last30": snapshot,
    }

    text = json.dumps(out, indent=2, ensure_ascii=False)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)
    print(text[:4000])


if __name__ == "__main__":
    main()
