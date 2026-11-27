# TradingView Desktop Capture Notes (MCP + CDP)

In this skill TradingView plays one role only: **chart screenshots** (visual evidence of the price action). All quotes and history come from stockanalysis.com — see the hard limits below. TradingView capture is entirely optional; if you don't run a TradingView Desktop + CDP/MCP bridge, skip this file and render charts with `scripts/make_chart.py`.

## 1. Connection check (before every capture)

1. Call `tradingview_tv_health_check` (or hit `http://localhost:9222/json` if you use a plain CDP bridge).
   - Connected → go to capture.
   - Down → quit and relaunch TradingView Desktop with `--remote-debugging-port=9222`, wait 5-10s, retry.
2. If it still fails, check something is listening: `lsof -i :9222`.

## 2. Hard limits (tested — do not rediscover)

- **`tradingview_quote_get` / `tradingview_data_get_ohlcv` / `tradingview_batch_run` support ONLY Binance crypto symbols.** Internally they convert the symbol to a Binance code and call `api.binance.com`; for equities like `NYSE:VST` they always fail with `fetch failed`.
  → For stock quotes/history **never** use these tools — use `scripts/fetch_stock.py`.
- `tradingview_data_get_study_values` depends on the `window.tvWidget` API and may return simulated values — never a basis for analysis.

## 3. Correct stock-chart navigation + capture

MCP has no "switch symbol" tool; navigate the chart tab directly over CDP (any CDP websocket client works — e.g. a ~10-line Node script that PUTs `/json/new`, or evaluates `location.href = ...` on the chart target):

```
https://www.tradingview.com/chart/?symbol=NYSE%3AVST&interval=D
```

- Symbol format: `{EXCHANGE}%3A{TICKER}` — exchanges like `NYSE`, `NASDAQ`, `OTCMKTS`, `AMEX`. If unsure, confirm via TradingView's search box or the exchange shown on the stockanalysis.com overview page.
- Interval mapping: `D` (daily), `W` (weekly), `1H`, `4H`, `60m`, matching the user's chosen timeframe.
- After navigating **wait ~8 seconds** for the chart to load (`sleep 8`), then call
  `tradingview_capture_screenshot` → save to `$WORK/screenshots/{slug}_{interval}_chart.png`.
- You may then *read* the PNG and describe visually obvious structure (gaps, platforms, trendline positions) in `1.Analyse.md`, but **all numbers come from `indicators.py` output**, never from eyeballing the chart.

## 4. Graceful fallback when Desktop is unavailable

- User has no TradingView Desktop, or the health check keeps failing → state clearly in the Phase-2 approval plan: "TradingView screenshots: unavailable, will skip", then run the rest normally. A matplotlib chart via `scripts/make_chart.py` is a fine substitute.
- Do **not** fight web Chrome for screenshots: on macOS, Chrome 136+ ignores `--remote-debugging-port` on the default profile. A custom `--user-data-dir` works in practice but is poor UX — only do it if the user explicitly asks.

## 5. Compliance

Screenshots are for personal study; keep disclaimers in the report; no bulk high-frequency scraping or resale of data.

---

## 中文摘要

本 skill 中 TradingView 只负责图表截图,行情/历史数据一律走 stockanalysis.com。截图前先做连接检查(health check / `lsof -i :9222`,端口 9222 需要 TradingView Desktop 以 `--remote-debugging-port=9222` 启动)。关键实测限制:`tradingview_quote_get`、`data_get_ohlcv`、`batch_run` 只支持 Binance 加密货币符号,对股票必然 `fetch failed`,严禁用于股票;`data_get_study_values` 可能返回模拟值,不可作为分析依据。正确流程:通过 CDP 把图表页导航到 `https://www.tradingview.com/chart/?symbol={交易所}%3A{代码}&interval={周期}`,等约 8 秒再 `capture_screenshot` 存到 `$WORK/screenshots/`;可以描述图上肉眼可见的形态,但所有数值以 indicators.py 为准。桌面端不可用时,在审批计划中标注"截图不可用,跳过",其余照常;不要折腾网页版 Chrome(macOS Chrome 136+ 默认用户目录忽略调试端口)。截图仅限个人学习,保留免责声明,不批量抓取或转售。
