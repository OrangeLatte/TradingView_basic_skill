# Phase 1 — Optional Input Checklist

Only two inputs are required: the **ticker** (e.g. `vst`, `aapl`, `tsla`) and the **timeframe** (e.g. `Daily × 5Y`, `Weekly × 10Y`).
For everything else, present the menu below to the user; anything they don't pick falls back to its default:

| Field | Options | Default |
|-------|---------|---------|
| Output language | English / 中文 / bilingual | Match the language of the user's request (English if unspecified) |
| Reader level | Beginner / intermediate / professional | Beginner |
| Indicator families | All 8, or a subset: technical, fundamentals, sentiment, money flow, volatility, liquidity, valuation, macro | All 8 |
| TradingView screenshot | Yes / No (needs a running TradingView Desktop + CDP bridge) | Yes if the bridge is available, otherwise skip |
| Fundamentals depth | Overview / full tabs (statistics + 3 statements + ratios + dividend + forecast) | Full |
| Peer comparison | None / 2–4 comparison tickers (each runs the same pipeline) | None |
| Output directory | Any path | `~/Desktop/{SLUG}-analysis` |
| File set | Any of `1.Analyse.md` / `2.Tutorial.md` / `3.Financials.md` | All three |
| Focus questions | What the user especially wants answered (e.g. "can I bottom-fish?", "is the dividend safe?") | None |

Suggested ask: paste the table once and add "reply `defaults` to start right away".

---

## 中文摘要

Phase 1 只强制两项:**标的**和**时间周期**。其余字段(输出语言、读者水平、指标类别、
TradingView 截图、基本面深度、同行对比、输出目录、文件集、侧重问题)以菜单形式列给用户,
不选则用默认值。发布版默认输出语言改为跟随用户请求语言(未指定则英文)。
提问方式:一次性把表格贴给用户,附一句"直接回复'默认'即可开始"。
