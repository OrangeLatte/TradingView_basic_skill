# TradingView_basic_skill

[English](README.md) | [简体中文](README.zh-CN.md)

An [opencode](https://opencode.ai) **skill** that scrapes public equity data from
[stockanalysis.com](https://stockanalysis.com), computes technical indicators locally,
and produces three beginner-friendly deliverables for any listed stock:

| File | Contents |
|---|---|
| `1.Analyse.md` | Technical report: trend, momentum, volatility, money flow, key levels, watchlist |
| `2.Tutorial.md` | Indicator reading guide — 8 indicator families explained with the ticker's own real numbers |
| `3.Financials.md` | Fundamentals deep-dive: valuation, balance sheet, cash flow, returns, dividends, ownership, consensus |

## How it works

```
fetch_stock.py  ──►  raw HTML + daily OHLCV JSON (5y)      (stdlib only)
parse_sa.py     ──►  structured fundamentals tables JSON   (stdlib only)
indicators.py   ──►  SMA/EMA/RSI/MACD/Bollinger/ATR/vol/OBV …  (numpy + pandas)
make_chart.py   ──►  price + SMA + volume PNG fallback     (matplotlib)
```

The skill itself (SKILL.md) orchestrates these scripts inside an opencode session:
it confirms optional inputs with you, shows an **approval plan before running**, then
writes the three markdown reports into your output folder.
Optional TradingView Desktop chart screenshots are supported if you have a
CDP bridge configured — otherwise `make_chart.py` renders the chart locally.

## Requirements

- Python 3 with `numpy`, `pandas`, `matplotlib`
- Network access to stockanalysis.com
- (Optional) TradingView Desktop + a CDP/MCP bridge on port 9222

## Install

```bash
git clone https://github.com/OrangeLatte/stock-deep-analysis.git
cp -R stock-deep-analysis/skills/stock-deep-analysis ~/.config/opencode/skills/
```

Then just ask opencode:

```
Analyze VST            # or: 帮我分析 NVDA
```

## Demo — VST (Vistra Energy, NYSE)

Run of the full pipeline on ticker **VST** (as of 2026-11-20):

![VST 5-year chart: close, SMA50/200, volume](demo/vst_chart.png)

Full generated reports:

- [demo/1.Analyse.md](demo/1.Analyse.md) — technical report (death cross, RSI, MACD, key levels)
- [demo/2.Tutorial.md](demo/2.Tutorial.md) — beginner indicator guide using VST's real numbers
- [demo/3.Financials.md](demo/3.Financials.md) — fundamentals deep-dive (revenue +19.8%, NI +135%, P/E ≈ 15.6)

Raw data used by the reports is included so you can verify every number:

- [demo/vst_hist_5y.json](demo/vst_hist_5y.json) — 5y daily OHLCV
- [demo/vst_indicators.json](demo/vst_indicators.json) — computed indicator snapshot

## Repository layout

```
skills/stock-deep-analysis/   # the skill — copy this into ~/.config/opencode/skills/
  SKILL.md                    # 4-phase workflow + known pitfalls
  scripts/                    # fetch_stock.py, parse_sa.py, indicators.py, make_chart.py
  references/                 # inputs checklist, output templates, TradingView notes
demo/                         # complete VST example (reports + data + chart)
```

## Data source & disclaimer

All market data comes from the public pages of
[stockanalysis.com](https://stockanalysis.com); scripts throttle requests and retry
with exponential backoff. This project is for **personal research and study only**.
Nothing here is investment advice; markets are risky and the reports may contain
errors — verify numbers against the raw JSON before making any decision.

MIT License © 2026 OrangeLatte.
