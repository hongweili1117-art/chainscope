# ChainScope · 产业链监控 / Supply-Chain Monitor

[中文](#中文) · [English](#english)

ChainScope 是一个本地运行、完全免费的产业链观察工具。它把 AI / 半导体产业链和数据中心电力链拆成若干层，每天拉取行情、计算技术指标，并生成一份带"产业链传导视角"的简报和网页仪表盘。

ChainScope is a free, locally run monitoring tool for the AI/semiconductor supply chain and the data-centre power chain. It splits both chains into layers, pulls daily market data, computes technical indicators, and produces a briefing and a web dashboard that read the market from a supply-chain perspective.

> 仅供研究与学习，不构成投资建议。 · For research and learning only. Not investment advice.

---

## 中文

### 一、它解决什么问题

市场上的行情软件按个股或指数看市场，但产业链上的资金流动往往是分层的：有时是下游需求（云厂商、AI 应用）先走强，带动芯片和设备；有时是上游原材料（铜、稀土、能源）先涨，成本压力向下游传导。ChainScope 的目的就是把分散的个股行情按产业链位置组织起来，回答两个问题：

1. 今天和近期，资金集中在产业链的哪一层？
2. 强势偏上游（成本推动）还是偏下游（需求拉动）？

它不预测涨跌，也不给买卖建议，而是把行情、指标和信号整理成结构化的判断材料。

### 二、覆盖范围

共监控 49 个标的，覆盖美股、欧股、日韩台股和大宗商品期货。

**基准指数（6个）**：标普500、纳斯达克综合、德国 DAX、欧洲斯托克50、费城半导体指数、VIX 恐慌指数。

**半导体主链（7层，从下游到上游）**

| 层级 | 内容 | 代表标的 |
|---|---|---|
| 1 | 下游 · 算力需求与应用 | 微软、亚马逊、谷歌、Meta、甲骨文、SAP |
| 2 | 芯片设计 · Fabless | 英伟达、AMD、博通、Marvell、英飞凌 |
| 3 | 存储 · HBM 高带宽内存 | 美光、SK海力士、三星电子 |
| 4 | 晶圆代工 · 制造 | 台积电（美股 ADR 与台股） |
| 5 | 半导体设备 | ASML、应用材料、泛林、科磊、ASM International、BESI |
| 6 | 半导体材料 · 硅片/化学/气体 | 信越化学、SUMCO、林德、液化空气 |
| 7 | 上游 · 原材料 | 铜、金、银期货，自由港，MP Materials，稀土 ETF |

**数据中心电力链（3层，作为 AI 算力的"隐藏上游"单列）**

| 层级 | 内容 | 代表标的 |
|---|---|---|
| 1 | 电力设备 · 数据中心侧 | Vertiv、伊顿、施耐德、西门子能源 |
| 2 | 发电 · 电力供应 | Constellation、Vistra、NRG |
| 3 | 一次能源 | Cameco、铀 ETF、天然气期货 |

### 三、它具体做什么

**1. 拉取行情**：通过 Yahoo Finance（yfinance）分批拉取一年的日线数据（开高低收量），存入本地 SQLite 数据库。分批加间隔，降低被限流的概率；单个标的失败不影响其他标的。

**2. 计算技术指标**：对每个标的计算 MA20/MA60 均线、RSI(14)、MACD(12,26,9)、布林带(20,2)、20日均量，以及 1日/5日/20日涨跌幅。

**3. 识别信号**：自动标出以下信号——均线金叉/死叉、RSI 超买(>70)/超卖(<30)、突破布林上轨/跌破下轨、MACD 柱状图翻红/翻绿、放量（成交量超过 20 日均量 1.5 倍）。

**4. 产业链分层分析**：每一层用中位数聚合（比均值更抗极端值），得到该层的 1/5/20 日表现和多空信号数。然后比较上游层和下游层的 20 日表现：上游明显更强，提示成本推动；下游明显更强，提示需求拉动；差距较小则判为均衡。

**5. 生成每日简报**（Markdown，存档在 `reports/` 文件夹），包含：市场总览、产业链分层热力、传导观察、焦点个股（价格、涨跌、RSI、MACD、信号）、风险提示。

**6. 网页仪表盘**：纵向产业链热力图、焦点个股 K 线图（含均线，最近 120 个交易日）、简报全文。

**7. 可选 AI 解读**：接入 DeepSeek（或其他兼容 OpenAI 格式的模型）后，简报开头会多一段约 300 字的分析。提示词限定模型只能基于给定数据、不得编造数字、不得给出绝对结论。不接入时系统照常运行，输出规则版简报。

### 四、使用方法

**准备**：安装 Python 3.10 或以上版本。Windows 安装时勾选"Add Python to PATH"；用 Anaconda 也可以。

**Windows（双击即可）**

1. 第一次使用：双击 `安装依赖.bat`，安装所需的 Python 包（只需一次）。
2. 每天更新：双击 `更新数据.bat`，拉取最新行情并生成简报，约 1–2 分钟。
3. 查看结果：双击 `打开仪表盘.bat`，浏览器会打开 http://127.0.0.1:5000 。看完关闭黑色命令窗口即可停止。

**Mac**：先在终端运行 `pip install -r requirements.txt`，之后双击 `更新数据.command` 和 `打开仪表盘.command`（首次可能需要右键 → 打开）。

**命令行**

```
pip install -r requirements.txt
python run_update.py     # 拉取行情、计算指标、生成简报
python run_web.py        # 启动仪表盘：http://127.0.0.1:5000
```

**演示模式**（不联网，先看界面）：

```
python seed_demo.py      # 生成随机模拟数据（不是真实行情）
python run_web.py
```

看完演示想换成真实数据：删除 `chainscope.db`，再运行 `run_update.py`。

### 五、自定义标的

所有标的都定义在 `config/supply_chains.yaml`，照着已有格式增删即可：

```yaml
  - id: chip_design
    name: "芯片设计 · Fabless"
    group: semiconductor      # semiconductor 或 power
    flow: 2                   # 产业链位置，越小越下游，越大越上游
    tickers:
      - {symbol: "NVDA", name: "英伟达", market: US, note: "GPU龙头", focus: true}
```

- `symbol`：Yahoo Finance 代码。欧股加交易所后缀（`.DE` 德国、`.PA` 巴黎、`.AS` 阿姆斯特丹），期货如 `HG=F`（铜）、`GC=F`（金）。
- `focus: true`：设为焦点股，会在简报中详细分析，并出现在仪表盘的 K 线下拉菜单里。

指标周期和信号阈值都在 `config/settings.py` 里调整。

### 六、启用 AI 解读（可选）

```
# Windows
set CHAINSCOPE_LLM_KEY=你的密钥
python run_update.py

# Mac / Linux
export CHAINSCOPE_LLM_KEY=你的密钥
python run_update.py
```

可用 `CHAINSCOPE_LLM_URL` 和 `CHAINSCOPE_LLM_MODEL` 改用其他模型。密钥只从环境变量读取，不要写进代码或提交到仓库。

### 七、局限

- 免费数据有延迟（15 分钟到数小时），适合每日和趋势观察，不适合盘中交易。
- 欧股免费数据偶有误差，重要判断请交叉验证。
- 单个技术信号噪音很大，应看多个信号是否共振；"成本推动/需求拉动"只是动量分布的提示，需结合财报和基本面判断。

### 八、文件结构

```
chainscope/
├── config/
│   ├── settings.py          # 全部参数（指标周期、阈值、LLM 设置）
│   └── supply_chains.yaml   # 产业链与标的定义
├── core/
│   ├── sources.py           # 行情获取（yfinance）
│   ├── db.py                # 本地数据库（SQLite）
│   ├── indicators.py        # 技术指标与信号
│   ├── chain.py             # 产业链聚合与传导分析
│   ├── llm.py               # 可选 AI 解读
│   └── report.py            # 简报生成
├── web/                     # Flask 网页仪表盘
├── run_update.py            # 每日更新
├── run_web.py               # 启动仪表盘
├── seed_demo.py             # 演示数据
└── 安装依赖.bat / 更新数据.bat / 打开仪表盘.bat   # Windows 启动器
```

---

## English

### 1. What problem it addresses

Standard market software shows individual stocks or indices. Money in a supply chain, however, tends to move by layer: sometimes downstream demand (cloud providers, AI applications) strengthens first and pulls chips and equipment along; sometimes upstream inputs (copper, rare earths, energy) rise first and cost pressure passes down the chain. ChainScope organises scattered market data by position in the supply chain to answer two questions:

1. Which layer of the chain is capital concentrating in, today and in recent weeks?
2. Is strength concentrated upstream (cost-push) or downstream (demand-pull)?

It does not forecast prices or give trading instructions. It turns prices, indicators and signals into structured material for one's own judgement.

### 2. Coverage

49 instruments across US, European, Japanese, Korean and Taiwanese equities and commodity futures.

**Benchmarks (6)**: S&P 500, Nasdaq Composite, DAX, Euro Stoxx 50, Philadelphia Semiconductor Index, VIX.

**Semiconductor chain (7 layers, downstream to upstream)**

| Layer | Content | Examples |
|---|---|---|
| 1 | Downstream · compute demand & applications | Microsoft, Amazon, Alphabet, Meta, Oracle, SAP |
| 2 | Chip design · fabless | Nvidia, AMD, Broadcom, Marvell, Infineon |
| 3 | Memory · HBM | Micron, SK Hynix, Samsung Electronics |
| 4 | Foundry · manufacturing | TSMC (US ADR and Taiwan listing) |
| 5 | Semiconductor equipment | ASML, Applied Materials, Lam Research, KLA, ASM International, BESI |
| 6 | Materials · wafers, chemicals, gases | Shin-Etsu, SUMCO, Linde, Air Liquide |
| 7 | Upstream · raw materials | Copper, gold and silver futures, Freeport, MP Materials, rare-earth ETF |

**Data-centre power chain (3 layers, tracked as the "hidden upstream" of AI compute)**

| Layer | Content | Examples |
|---|---|---|
| 1 | Power equipment · data-centre side | Vertiv, Eaton, Schneider Electric, Siemens Energy |
| 2 | Generation · power supply | Constellation, Vistra, NRG |
| 3 | Primary energy | Cameco, uranium ETF, natural gas futures |

### 3. What it does

**1. Data collection**: downloads one year of daily OHLCV data via Yahoo Finance (yfinance) in batches with pauses to reduce rate limiting, and stores it in a local SQLite database. A failed ticker does not affect the others.

**2. Indicators**: MA20/MA60, RSI(14), MACD(12,26,9), Bollinger Bands(20,2), 20-day average volume, and 1-, 5- and 20-day returns for every instrument.

**3. Signals**: moving-average golden/death cross, RSI overbought (>70) / oversold (<30), breaks of the upper/lower Bollinger band, MACD histogram turning positive/negative, and volume spikes (above 1.5× the 20-day average).

**4. Layer analysis**: each layer is aggregated by its median (more robust to outliers than the mean), giving 1-, 5- and 20-day performance and a count of bullish/bearish signals. The tool then compares the 20-day performance of upstream and downstream layers: clearly stronger upstream suggests cost-push, clearly stronger downstream suggests demand-pull, and a small gap is reported as balanced.

**5. Daily briefing** (Markdown, archived in `reports/`): market overview, layer heatmap, transmission analysis, focus stocks (price, returns, RSI, MACD, signals) and risk notes.

**6. Web dashboard**: vertical supply-chain heatmap, candlestick charts with moving averages for focus stocks (last 120 trading days), and the full briefing.

**7. Optional AI commentary**: with a DeepSeek key (or any OpenAI-compatible model), the briefing opens with a ~300-word analysis. The prompt restricts the model to the data provided, forbids invented figures and absolute claims. Without a key, the tool runs as usual and produces the rule-based briefing.

### 4. How to use it

**Requirement**: Python 3.10 or later. On Windows, tick "Add Python to PATH" during installation; Anaconda also works.

**Windows (double-click)**

1. First time only: run `安装依赖.bat` (Install dependencies).
2. Daily update: run `更新数据.bat` (Update data). It fetches prices and writes the briefing in about 1–2 minutes.
3. View results: run `打开仪表盘.bat` (Open dashboard). Your browser opens http://127.0.0.1:5000. Close the black command window to stop the server.

**Mac**: run `pip install -r requirements.txt` in Terminal once, then double-click `更新数据.command` and `打开仪表盘.command` (the first time, right-click → Open).

**Command line**

```
pip install -r requirements.txt
python run_update.py     # fetch data, compute indicators, write the briefing
python run_web.py        # start the dashboard at http://127.0.0.1:5000
```

**Demo mode** (no internet needed, to preview the interface):

```
python seed_demo.py      # generates random simulated data, not real prices
python run_web.py
```

To switch from demo to real data, delete `chainscope.db` and run `run_update.py`.

### 5. Customising the watchlist

All instruments are defined in `config/supply_chains.yaml`:

```yaml
  - id: chip_design
    name: "芯片设计 · Fabless"
    group: semiconductor      # semiconductor or power
    flow: 2                   # position in the chain: lower = downstream, higher = upstream
    tickers:
      - {symbol: "NVDA", name: "英伟达", market: US, note: "GPU龙头", focus: true}
```

- `symbol`: Yahoo Finance ticker. European stocks need an exchange suffix (`.DE` Germany, `.PA` Paris, `.AS` Amsterdam); futures look like `HG=F` (copper) or `GC=F` (gold).
- `focus: true`: marks a focus stock, analysed in detail in the briefing and available in the dashboard's chart menu.

Indicator periods and signal thresholds are set in `config/settings.py`.

### 6. Enabling AI commentary (optional)

```
# Windows
set CHAINSCOPE_LLM_KEY=your_key
python run_update.py

# Mac / Linux
export CHAINSCOPE_LLM_KEY=your_key
python run_update.py
```

`CHAINSCOPE_LLM_URL` and `CHAINSCOPE_LLM_MODEL` switch to another model. The key is read only from the environment; never write it into the code or commit it.

### 7. Limitations

- Free data is delayed (15 minutes to several hours): suitable for daily and trend observation, not intraday trading.
- Free data for European stocks is occasionally inaccurate; cross-check important figures.
- Single technical signals are noisy; look for several signals confirming each other. The cost-push/demand-pull reading only describes the distribution of momentum and needs earnings and fundamentals to be confirmed.

### 8. Project structure

```
chainscope/
├── config/
│   ├── settings.py          # all parameters (indicator periods, thresholds, LLM settings)
│   └── supply_chains.yaml   # chain layers and instruments
├── core/
│   ├── sources.py           # data download (yfinance)
│   ├── db.py                # local database (SQLite)
│   ├── indicators.py        # indicators and signals
│   ├── chain.py             # layer aggregation and transmission analysis
│   ├── llm.py               # optional AI commentary
│   └── report.py            # briefing generation
├── web/                     # Flask dashboard
├── run_update.py            # daily update
├── run_web.py               # start the dashboard
├── seed_demo.py             # demo data
└── 安装依赖.bat / 更新数据.bat / 打开仪表盘.bat   # Windows launchers
```

---

Author: Hongwei Li
