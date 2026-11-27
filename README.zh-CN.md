# stock-deep-analysis(opencode 技能)

[English](README.md) | **中文**

一个 [opencode](https://opencode.ai) 技能:对任意美股/加股标的抓取 [stockanalysis.com](https://stockanalysis.com) 公开数据,计算全套技术指标,并产出三份"新手友好"的深度分析报告。

## 它做什么

给它一个代码(如 `VST`、`NVDA`),它会:

1. **抓取** — `fetch_stock.py` 拉取概览/统计/财务/资产负债/现金流/比率/分红/预期 8 个页面 + 5 年日线历史(stdlib,带重试与限速)。
2. **解析** — `parse_sa.py` 把页面表格提取为结构化 JSON。
3. **计算** — `indicators.py`(numpy/pandas)算 SMA/EMA/RSI/MACD/布林带/ATR/已实现波动率/OBV/回撤/多周期收益等。
4. **成文** — 按 `references/output-templates.md` 模板写三份交付物:

| 文件 | 内容 |
|---|---|
| `1.Analyse.md` | 技术面报告:趋势结构、动量、波动、资金流、关键价位、技术-基本面分歧、观察清单 |
| `2.Tutorial.md` | 教学指南:8 大指标族(技术/基本面/情绪/资金流/波动/流动性/估值/宏观),用该标的真实数字逐步演算 |
| `3.Financials.md` | 基本面手册:估值、资产负债表、利润表、现金流、回报率、分红、股权结构与分析师、一致预期、综合判读 |

流程内置**审批门**:动手前 always 先向你确认输入与范围。

## 要求

- Python 3 + `numpy` `pandas` `matplotlib`
- 可选:TradingView Desktop(CDP 9222)用于图表截图;没有就自动跳过,用 `make_chart.py` 本地出图

## 安装

```bash
git clone https://github.com/OrangeLatte/stock-deep-analysis
cp -R stock-deep-analysis/skills/stock-deep-analysis ~/.config/opencode/skills/
```

然后在 opencode 里直接说:`帮我分析 VST` 或 `Analyze NVDA`。

## Demo:VST (Vistra Energy)

以下是本技能对 `VST` 的完整真实输出(示例报告为英文原始运行产物):

![VST 日线:收盘价 + SMA50/200 + 成交量](demo/vst_chart.png)

- [1.Analyse.md — 技术面报告](demo/1.Analyse.md)
- [2.Tutorial.md — 指标教学](demo/2.Tutorial.md)
- [3.Financials.md — 基本面手册](demo/3.Financials.md)
- 原始数据:[vst_hist_5y.json](demo/vst_hist_5y.json) · [vst_indicators.json](demo/vst_indicators.json)

报告要点(截至 2026-11-20):收盘 $115.25,SMA20/50/200 死叉排列,2024 年 +258% 后回撤;但营收 TTM +19.8%、净利润 +135% —— 技术面与基本面明显分歧,报告教读者如何解读这种分歧。

## 仓库结构

```
skills/stock-deep-analysis/   # 技能本体(拷到 ~/.config/opencode/skills/ 即可用)
  SKILL.md                    # 4 阶段流程 + 已知坑
  scripts/                    # fetch_stock / parse_sa / indicators / make_chart
  references/                 # 输入清单、输出模板、TradingView 注意事项(英中双语)
demo/                         # VST 完整示例输出 + 数据 + 图表
```

## 数据来源与免责声明

- 数据来自 [stockanalysis.com](https://stockanalysis.com) 公开页面,仅供个人学习研究,请遵守其服务条款,勿批量抓取或转售。
- 所有产出**不构成投资建议**,仅作教育与研究参考。

MIT License © 2026 OrangeLatte
