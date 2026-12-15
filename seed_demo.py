#!/usr/bin/env python3
# ============================================================================
#  seed_demo.py  ——  生成「演示数据」，让你在拉真实行情前先预览界面
#  ★ 注意：这里产生的是【随机模拟数据】，不是真实行情，仅用于看界面长什么样
#  正式使用请运行 run_update.py 拉取真实数据
# ============================================================================
import os
import sys
import random
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from datetime import datetime
from core import sources, db, indicators, chain as chainmod, report

print("=" * 60)
print("  生成演示数据（随机模拟，非真实行情！仅供预览界面）")
print("=" * 60)

db.init_db()
chain = sources.load_chain()
symbols = sources.collect_symbols(chain)

random.seed(7)
np.random.seed(7)
dates = pd.bdate_range(end=datetime.now(), periods=250)
for sym in symbols:
    base = random.uniform(20, 400)
    drift = random.uniform(-0.0010, 0.0018)
    vol = random.uniform(0.012, 0.030)
    p = [base]
    for _ in range(len(dates) - 1):
        p.append(p[-1] * math.exp(drift + np.random.normal(0, vol)))
    c = np.array(p)
    o = c * (1 + np.random.normal(0, 0.003, len(c)))
    h = np.maximum(o, c) * (1 + abs(np.random.normal(0, 0.004, len(c))))
    lo = np.minimum(o, c) * (1 - abs(np.random.normal(0, 0.004, len(c))))
    v = np.random.uniform(1e6, 5e7, len(c))
    df = pd.DataFrame({"open": o, "high": h, "low": lo, "close": c, "volume": v}, index=dates)
    db.save_prices(sym, df)

snapshots = {}
for sym in symbols:
    dfp = db.load_prices(sym)
    ind = indicators.compute_indicators(dfp)
    snapshots[sym] = indicators.latest_snapshot(ind)

analysis = chainmod.analyze_chain(chain, snapshots)
date_str = datetime.now().strftime("%Y-%m-%d")
md = report.build_report(chain, snapshots, analysis, date_str)
db.save_report(date_str, md)

n, k = db.count_prices()
print(f"\n已生成演示数据：{n} 条 / {k} 个标的")
print("现在运行  python run_web.py  打开浏览器预览界面")
print("（看完后想用真实数据，删掉 chainscope.db 再运行 run_update.py）")
