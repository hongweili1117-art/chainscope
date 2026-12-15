# ============================================================================
#  产业链分析  ——  把单只股票的指标，升维成「产业链视角」
#  核心问题：钱在产业链的哪一层？强势在上游(成本端)还是下游(需求端)？
# ============================================================================
import statistics

from config import settings as S


def analyze_chain(chain, snapshots):
    """
    输入产业链定义 + 各标的事实卡，输出每层的聚合状态与传导分析
    snapshots: {symbol: snap or None}
    """
    layers_out = []
    for layer in chain.get("layers", []):
        members = []
        for t in layer.get("tickers", []):
            members.append({
                "symbol": t["symbol"],
                "name": t["name"],
                "market": t.get("market"),
                "note": t.get("note"),
                "focus": t.get("focus", False),
                "snap": snapshots.get(t["symbol"]),
            })
        layers_out.append({
            "id": layer["id"],
            "name": layer["name"],
            "group": layer.get("group"),
            "flow": layer.get("flow"),
            "desc": layer.get("desc"),
            "members": members,
            "agg": _aggregate(members),
        })
    return {"layers": layers_out, "transmission": _transmission(layers_out)}


def _aggregate(members):
    """把一层内所有标的的表现聚合成该层的代表值"""
    agg = {}

    def values(key):
        return [m["snap"][key] for m in members
                if m["snap"] and m["snap"].get(key) is not None]

    for key in [f"chg_{d}d" for d in S.MOMENTUM_DAYS]:
        vals = values(key)
        if vals:
            agg[key] = (statistics.median(vals) if S.LAYER_AGG == "median"
                        else statistics.mean(vals))
            agg[key + "_n"] = len(vals)
        else:
            agg[key] = None
            agg[key + "_n"] = 0

    bull = bear = 0
    for m in members:
        if m["snap"]:
            for s in m["snap"].get("signals", []):
                if s[1] == "bull":
                    bull += 1
                elif s[1] == "bear":
                    bear += 1
    agg["bull_signals"] = bull
    agg["bear_signals"] = bear
    return agg


def _transmission(layers_out):
    """沿产业链方向看动量分布，找出最强/最弱环节"""
    def describe(group):
        layers = sorted([l for l in layers_out if l["group"] == group],
                        key=lambda x: x["flow"])
        rows = [{
            "name": l["name"], "flow": l["flow"],
            "chg_5d": l["agg"].get("chg_5d"),
            "chg_20d": l["agg"].get("chg_20d"),
        } for l in layers]
        valid = [r for r in rows if r["chg_20d"] is not None]
        return {
            "rows": rows,
            "strongest": max(valid, key=lambda r: r["chg_20d"]) if valid else None,
            "weakest": min(valid, key=lambda r: r["chg_20d"]) if valid else None,
            # 上游=flow大，下游=flow小；比较两端动量，提示传导方向
            "upstream_vs_downstream": _direction(valid),
        }
    return {"semiconductor": describe("semiconductor"),
            "power": describe("power")}


def _direction(valid_rows):
    """粗略判断强势偏上游还是下游（仅作提示，含义需结合基本面）"""
    if len(valid_rows) < 2:
        return None
    flows = [r["flow"] for r in valid_rows]
    mid = (min(flows) + max(flows)) / 2
    downstream = [r["chg_20d"] for r in valid_rows if r["flow"] <= mid]
    upstream = [r["chg_20d"] for r in valid_rows if r["flow"] > mid]
    if not downstream or not upstream:
        return None
    du, uu = statistics.mean(downstream), statistics.mean(upstream)
    if uu - du > 1.0:
        return ("upstream", uu - du)      # 上游更强 → 偏成本端驱动
    elif du - uu > 1.0:
        return ("downstream", du - uu)    # 下游更强 → 偏需求端驱动
    return ("balanced", abs(du - uu))
