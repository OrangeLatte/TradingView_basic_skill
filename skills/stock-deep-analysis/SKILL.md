---
name: stock-deep-analysis
description: Scrape and analyze a stock's fundamentals + K-line/technical indicators (stockanalysis.com data, optional TradingView Desktop chart capture) and produce beginner-friendly deliverables (technical analysis, indicator tutorial, fundamentals deep-dive). Use whenever the user asks to 分析某只股票/标的, look at a ticker (e.g. "analyze VST", "帮我看看NVDA"), review fundamentals, K线/技术指标, P/E P/B/EV-EBITDA, or scrape stockanalysis.com / TradingView data for an equity — even if they don't say "analyze" explicitly. Always run the input-collection and approval gate BEFORE executing.
---

# Stock Deep Analysis — Scrape + Analyze

Distilled from a full VST (Vistra) analysis session. Three phases, with a **hard approval gate** between planning and execution: collect inputs → show optional fields + scrape plan → wait for user 审核 → execute → write deliverables.

## Required inputs (ask if missing)

| Field | Meaning | Example |
|-------|---------|---------|
| 标的 | stockanalysis.com slug (US equity ticker; `NYSE:VST`/`NASDAQ:AAPL` → strip prefix, lowercase) | `vst` |
| 时间周期 | bar interval + lookback for the K-line/technical leg | `Daily × 5Y` |

If the user gives an exchange-prefixed symbol, keep the prefix only for the TradingView chart URL; use the bare lowercase ticker as the stockanalysis slug.

## Phase 1 — Before running: offer optional fields

Present the checklist in `references/inputs-checklist.md` (compact table) and let the user pick/drop:
output language, reader level, which of the 8 indicator categories, TradingView screenshot yes/no, fundamentals depth, peer comparisons, output dir, file set.
Defaults if user just says "go": output language matching the user's request (English if unspecified), beginner level, all 8 categories, screenshot if Desktop available, full fundamentals tabs, output to `~/Desktop/{SLUG}-analysis/`.

## Phase 2 — Approval gate (never skip)

Print the concrete scrape plan and ask for explicit confirmation ("审核后开始执行"):

1. **stockanalysis.com** (curl, Chrome UA): pages `overview, statistics, financials(income), balance-sheet, cash-flow-statement, ratios, dividend, forecast` + `/api/symbol/s/{slug}/history?range={R}&period={P}`. Note: no `/estimates`, `/earnings`, `/segments` pages exist (404) — estimates/analyst data live on `/forecast/`; single-segment companies have no breakdowns.
2. **TradingView Desktop** (only if user opted in): what is captured is the **daily (or requested interval) chart page** for `{EXCHANGE}:{TICKER}` at the requested interval via CDP `navigateTV()` + `capture_screenshot`. See `references/tradingview-notes.md`. The MCP `tradingview_quote_get`/`tradingview_data_get_ohlcv` tools work **only for Binance crypto symbols** — never use them for equities (they fail with "fetch failed").
3. **Local compute**: `indicators.py` (pandas) → SMA20/50/100/200, EMA12/26, RSI14, MACD(12,26,9), Bollinger(20,2)+%B, ATR14%, realized vol, OBV slope, relative volume, drawdown, 52w position, multi-horizon returns.

Do not fetch anything until the user approves.

## Phase 3 — Execute

```bash
# SKILL_DIR = the directory containing this SKILL.md
# e.g. ~/.config/opencode/skills/stock-deep-analysis (installed)
#   or <clone>/skills/stock-deep-analysis (this repo)
SKILL_DIR=~/.config/opencode/skills/stock-deep-analysis
WORK=~/Desktop/{SLUG}-analysis; mkdir -p "$WORK/data"
python3 "$SKILL_DIR/scripts/fetch_stock.py" {slug} --range 5Y --period Daily --outdir "$WORK/data"
python3 "$SKILL_DIR/scripts/parse_sa.py" "$WORK/data"
python3 "$SKILL_DIR/scripts/indicators.py" "$WORK/data/{slug}_hist.json" -o "$WORK/data/{slug}_indicators.json"
```

- `fetch_stock.py` → `data/page_*.html` + `data/{slug}_hist.json` (bars newest-first; reverse before use). Rate-limit/backoff ≤3 built in.
- `parse_sa.py` → `data/sa_tables.json` (tables per page; statement columns are TTM, FY-1..FY-5).
- `indicators.py` → `data/{slug}_indicators.json` + console summary.
- TradingView (fully optional; only if the user opted in and runs a TradingView MCP/CDP bridge): check the CDP connection → if down, relaunch TradingView Desktop with `--remote-debugging-port=9222` → via CDP navigate the chart tab to `https://www.tradingview.com/chart/?symbol={EX}%3A{TK}&interval={TF}` → wait ~8s → capture a screenshot to `$WORK/screenshots/`. See `references/tradingview-notes.md`. If no TradingView bridge is available, skip — `fetch_stock.py` + a matplotlib chart (see `demo/` in this repo's companion scripts) cover the visual need.

## Phase 4 — Write deliverables

Follow `references/output-templates.md`. Standard set (adjust per Phase-1 choices):

- `1.Analyse.md` — the actual technical read of the symbol: snapshot table, trend regime (MA stack/death cross), momentum (RSI/MACD/Bollinger), volatility (ATR/realized vol), volume & flow (rel-vol, OBV), key levels, 52w context, fundamental-vs-price divergence callout, scenario/levels watchlist, disclaimer.
- `2.Tutorial.md` — beginner guide to reading the 8 indicator families (Technical, Fundamental, Sentiment, Capital Flow, Volatility, Liquidity, Valuation, Macroeconomic), each with "what it is / how to read / VST-style worked example / common traps".
- `3.Financials.md` — fundamentals deep-dive from `sa_tables.json`: valuation multiples + 5-yr history, balance sheet & health, income & margins, cash flow (flag non-recurring items), returns vs WACC, dividends/shareholder yield, ownership & short interest & analyst targets, forward estimates, synthesis + one-line glossary.

Every number in the files must trace back to the fetched JSON/tables. Compute derived stats (margins, growth, yields) from raw values, don't guess. Cross-check quoted headline numbers (e.g. statistics PE) against computed ones.

## Known pitfalls (learned the hard way)

- Yahoo Finance API returns a bot-challenge HTML page — do not use; stockanalysis.com works with a Chrome UA.
- `ann_ret_1y_pct`-style power formulas are easy to get wrong; use simple horizon returns.
- Income-statement NI ≠ cash-flow NI (GAAP adjustments) — label which one a figure came from.
- TradingView Desktop CDP port 9222 requires the app launched with `--remote-debugging-port=9222`; a plain launch won't connect. On macOS, Chrome with the default profile also ignores the debug port (needs a custom `--user-data-dir`). If you have no TradingView/CDP bridge at all, skip screenshots and render charts locally with matplotlib (`scripts/make_chart.py`).
- Long tool outputs (page dumps) → save to disk, keep paths in context, parse with scripts, not by reading HTML raw.
