# Output File Templates (three deliverables)

Every number must trace back to the JSON under `$WORK/data/`. After writing, spot-check 3-5 key figures against the raw JSON.
Language and reader level follow the user's Phase 1 choices (default: English matching the user's request, zero-background reader).

---

## 1.Analyse.md — Technical analysis report

Structure:

```markdown
# {Company} ({TICKER}) — Technical Analysis
> Data as of {asof}; source: stockanalysis.com price history + TradingView screenshot (if captured)
> For education only — not investment advice

## 1. Snapshot
Table: last price, day change, 5d/20d/60d/1y change, YTD, 52w high/low (with % above the low),
drawdown from peak, annualized volatility (20d), ATR%, RSI14

## 2. Trend structure (explain how to read first, then the conclusion)
- MA stack: price vs SMA20/50/100/200; bullish/bearish alignment; golden/death cross state
- Conclusion: {uptrend/downtrend/range}, with the key evidence

## 3. Momentum
- RSI14 value and what its zone means; MACD histogram (sign, widening/narrowing — cite hist_widening)
- Bollinger %B position (riding upper / mid / lower band)

## 4. Volatility & liquidity
- ATR{value} = {x}% of price → what that daily swing means for stop placement and position sizing
- 20d realized vol vs normal; day volume vs 20d average (rel_vol) — expansion or contraction

## 5. Money flow
- OBV 20d slope → accumulation or distribution; combine with recent price/volume for the call

## 6. Key levels
Table: resistance 1/2 (e.g. SMA20, prior shelf), support 1/2 (e.g. 52w low, round number)
Levels must come from the data (52w hi/lo, moving averages, Bollinger) — never fabricated

## 7. Technical vs fundamental divergence
One-liner contrasting the price trend direction with the fundamentals direction (earnings growth,
valuation); cite 3.Financials.md data to show where the tension is and pose "the question to answer"

## 8. Watchlist (what to check over the next 1-3 months)
- 3-6 verifiable triggers (e.g. "reclaim SMA50 on above-average volume", "loses 52w low")

## Screenshot
{ TradingView screenshot reference, if available }
```

---

## 2.Tutorial.md — Zero-background reading guide (8 indicator families)

Use the same four-part format for every family:

```markdown
## N. {Indicator family}
**What it is**: one plain-language definition
**How to read**: which representative indicators to watch, what counts as high/low, common thresholds
**Worked example with {TICKER}**: use this run's real data for 1-2 examples (show the arithmetic)
**Beginner traps**: 1-2 common misreadings
```

The 8 families and representative indicators:

1. **Technical** — SMA/EMA, RSI, MACD, Bollinger (demo with this run's indicators JSON)
2. **Fundamental** — revenue/net income/EPS growth, margins, ROE (cite the scraped pages)
3. **Sentiment** — analyst rating distribution, price targets, options put/call (say where to look if no data), fear & greed index
4. **Money flow** — OBV, relative volume, short interest, institutional ownership changes
5. **Volatility** — ATR, realized vol, Beta, Bollinger bandwidth (use this run's ATR% and realized vol to show "±1 ATR ≈ the typical daily range")
6. **Liquidity** — average dollar volume, bid/ask spread, days-to-cover, float vs market cap
7. **Valuation** — PE/Forward PE/PS/PB/EV-EBITDA/PEG (emphasize the "a multiple = how many years to pay it back" intuition + always compare peers)
8. **Macroeconomic** — rates, CPI, GDP, sector-specific variables (a power stock → electricity prices / demand / AI datacenter load); explain "how the macro transmits to price through the discount rate and earnings expectations"

End with a section **"Linking all 8 families: a decision checklist"** — macro sets the environment → fundamentals set the quality → valuation sets the price → technical/money-flow set the timing → sentiment is a contrarian thermometer.

---

## 3.Financials.md — Fundamentals detail handbook

Data source: `sa_tables.json` (the stockanalysis tabs). Column format is uniformly
`TTM | FY-1 | FY-2 | FY-3 | FY-4 | FY-5`. For each section: table first, then a plain-language "how to read" note.

```markdown
# {Company} — Financial Detail Handbook

## A. Valuation multiples (with 5-year history)
PE/Forward PE/PS/PB/P/TangibleB/PEG/EV-Sales/EV-EBITDA/EV-EBIT/EV-FCF/FCF yield/earnings yield
→ how to read + compare vs 5 years ago: where does today sit in the company's own history percentile

## B. Balance sheet & financial health
Cash/total debt/net debt (per share), current/quick ratio, D/E, Debt/EBITDA, interest coverage,
equity composition (preferred/APIC/retained/treasury), BVPS vs tangible BV (explain negatives)
→ how to read: leverage cycle, refinancing risk

## C. Income statement & margins
Revenue/gross profit/operating profit/pre-tax/NI/EPS over 5 years + growth; segment revenue (if any,
note what negative "intersegment eliminations" rows mean); gross/operating/net/EBITDA margin trend table

## D. Cash flow statement
OCF/CapEx/FCF over 5 years; D&A; acquisition spend; call out unusual line items individually
(e.g. nuclear decommissioning trust contributions); dividend & buyback cash flows; net borrowing
→ stress "cash is harder to fake than profit"; FCF/NI conversion rate

## E. Returns & efficiency
ROE/ROA/ROIC/ROCE vs WACC (ROIC > WACC = value creation); revenue/profit per employee; asset turnover

## F. Dividends & shareholder returns
Payout ratio, dividend growth (years), FCF dividend coverage, buyback yield, total shareholder yield
(if a quarterly dividend table exists, list the last 8 payments)

## G. Ownership / short interest / analysts
Insider/institutional %, float; short interest (% of float, days to cover, MoM change);
analyst rating distribution, price targets (low/avg/med/high vs current %), recent rating actions

## H. Consensus estimates (next 2-3 fiscal years)
Revenue/EPS/FCF estimates with implied growth; upgrade/downgrade trend; forward PE on estimates

## I. Synthesis
Answer in 5-8 bullets: does this business make money? is it improving? can the balance sheet survive?
is the cash real? what assumptions does today's valuation embed? how do you reconcile the contradiction
with the technical read in 1.Analyse.md?

## Appendix: glossary
One-line explanation of every metric used (PE, PB, EV, EBITDA, ROIC, WACC, FCF, %B, ATR, OBV,
days-to-cover ...), written for beginners
```

---

## General writing rules

- Gloss each English indicator at first use in the reader's language, e.g. `RSI (Relative Strength Index / 相对强弱指数)` when writing Chinese
- Keep table precision consistent with the JSON (usually 1-2 decimals); state units explicitly ($M, %, x)
- Conclusions must separate "data fact" from "inference based on the fact"
- All three files carry a disclaimer up top and note the data as-of date at the end

---

## 中文摘要

本文件定义三份交付物的模板。`1.Analyse.md` 技术面报告:快照表(现价/多周期涨跌/52周位置/回撤/波动率/ATR%/RSI)→ 趋势结构(均线排列、金叉死叉)→ 动量(RSI/MACD柱/布林%B)→ 波动与流动性(ATR含义、rel_vol)→ 资金流(OBV斜率)→ 关键价位(必须来自数据,不得编造)→ 技术面 vs 基本面分歧点 → 观察清单(3-6条可验证触发条件)。
`2.Tutorial.md` 零基础教程:8 大指标族(技术/基本面/情绪/资金流/波动率/流动性/估值/宏观),每族四段式"是什么/怎么读/用本标的数据演示/新手陷阱",结尾给串联决策检查表。
`3.Financials.md` 基本面手册:基于 sa_tables.json,列格式 TTM|FY-1..FY-5,分 A估值倍数、B资产负债健康、C利润与利润率、D现金流、E回报率、F分红股东回报、G股权空头分析师、H一致预期、I综合判读 + 术语表。
通用规则:所有数字可追溯到 data/ JSON 并抽查;指标首次出现给读者语言对照;区分事实与推断;三份文件都带免责声明与数据截至日。
