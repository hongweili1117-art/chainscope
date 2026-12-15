# ============================================================================
#  Flask 应用  ——  网页仪表盘的后端
# ============================================================================
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from flask import Flask, render_template, jsonify, request

from core import db, sources, indicators, chain as chainmod

app = Flask(__name__)


@app.template_filter("pct")
def pct_filter(x):
    if x is None:
        return "—"
    return f"{'+' if x >= 0 else ''}{x:.2f}%"


def _load_state():
    """读库 → 算指标 → 产业链分析（不重新联网，用 run_update 存好的数据）"""
    chain = sources.load_chain()
    symbols = sources.collect_symbols(chain)
    snapshots = {}
    for s in symbols:
        df = db.load_prices(s)
        if df is None or df.empty:
            snapshots[s] = None
        else:
            ind = indicators.compute_indicators(df)
            snapshots[s] = indicators.latest_snapshot(ind)
    analysis = chainmod.analyze_chain(chain, snapshots)
    return chain, snapshots, analysis


@app.route("/")
def dashboard():
    chain, snapshots, analysis = _load_state()
    report = db.load_latest_report()
    focus = []
    for layer in chain["layers"]:
        for t in layer["tickers"]:
            if t.get("focus"):
                focus.append({"symbol": t["symbol"], "name": t["name"]})
    return render_template("dashboard.html", chain=chain, snapshots=snapshots,
                           analysis=analysis, report=report, focus=focus)


@app.route("/api/ohlc")
def api_ohlc():
    """给前端画 K 线用，返回最近 120 天 OHLC + 均线"""
    symbol = request.args.get("symbol", "")
    df = db.load_prices(symbol)
    if df is None or df.empty:
        return jsonify({"error": "no data"}), 404
    ind = indicators.compute_indicators(df).tail(120)

    def col(name):
        if name not in ind.columns:
            return []
        return [None if pd.isna(v) else round(float(v), 4) for v in ind[name]]

    return jsonify({
        "symbol": symbol,
        "dates": [d.strftime("%Y-%m-%d") for d in ind.index],
        "open": col("open"), "high": col("high"),
        "low": col("low"), "close": col("close"),
        "ma_short": col("ma_short"), "ma_long": col("ma_long"),
    })
