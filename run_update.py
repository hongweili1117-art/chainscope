#!/usr/bin/env python3
# ============================================================================
#  run_update.py  ——  每日数据更新（手动双击运行，或交给定时任务）
#  流程：拉行情 → 算指标 → 产业链分析 → 生成简报
# ============================================================================
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime
from config import settings as S
from core import sources, db, indicators, chain as chainmod, report


def main():
    print("=" * 60)
    print("  ChainScope 产业链监控 · 数据更新")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)

    db.init_db()
    chain = sources.load_chain()
    symbols = sources.collect_symbols(chain)
    print(f"\n[1/4] 共 {len(symbols)} 个标的，开始拉取行情（约需 1-2 分钟）...")

    result, failed = sources.fetch_history(symbols)
    print(f"      成功 {len(result)} 个" + (f"，失败 {len(failed)} 个" if failed else ""))
    if failed:
        print("      失败标的：" + ", ".join(failed))
        print("      （失败常因 Yahoo 临时限流或代码变动，可稍后重跑）")

    print("\n[2/4] 写入数据库...")
    for sym, df in result.items():
        db.save_prices(sym, df)
    n, k = db.count_prices()
    print(f"      已存 {n} 条行情，覆盖 {k} 个标的")

    print("\n[3/4] 计算指标与信号...")
    snapshots = {}
    for sym in symbols:
        dfp = db.load_prices(sym)
        if dfp is None or dfp.empty:
            snapshots[sym] = None
        else:
            ind = indicators.compute_indicators(dfp)
            snapshots[sym] = indicators.latest_snapshot(ind)
    analysis = chainmod.analyze_chain(chain, snapshots)

    print("\n[4/4] 生成简报"
          + ("（含 LLM 解读）" if S.LLM_ENABLED else "（规则版，未启用 LLM）") + "...")
    date_str = datetime.now().strftime("%Y-%m-%d")
    md = report.build_report(chain, snapshots, analysis, date_str)
    db.save_report(date_str, md)

    os.makedirs(S.REPORT_DIR, exist_ok=True)
    fp = os.path.join(S.REPORT_DIR, f"report_{date_str}.md")
    with open(fp, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"      简报已存档：{fp}")
    print("\n完成 ✓  运行  python run_web.py  打开仪表盘查看")


if __name__ == "__main__":
    main()
