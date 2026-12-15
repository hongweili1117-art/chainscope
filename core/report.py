# ============================================================================
#  简报生成  ——  把所有事实整合成一份每日简报（Markdown）
#  确定性部分（规则生成）永远有；LLM 解读是可选的锦上添花
# ============================================================================
from datetime import datetime

from config import settings as S
from core import llm


# ---------- 格式化小工具 ----------

def _pct(x):
    if x is None:
        return "—"
    return f"{'+' if x >= 0 else ''}{x:.2f}%"


def _arrow(x):
    if x is None:
        return "·"
    return "▲" if x > 0 else ("▼" if x < 0 else "—")


def _focus_symbols(chain):
    out = []
    for layer in chain.get("layers", []):
        for t in layer.get("tickers", []):
            if t.get("focus"):
                out.append((t["symbol"], t["name"], layer["name"]))
    return out


# ---------- 把事实打包给 LLM ----------

def _collect_facts(chain, snapshots, analysis, date_str):
    lines = [f"日期：{date_str}", "", "【市场总览】"]
    for b in chain.get("benchmarks", []):
        s = snapshots.get(b["symbol"])
        if s:
            lines.append(f"- {b['name']}：今日{_pct(s.get('chg_1d'))}，5日{_pct(s.get('chg_5d'))}")

    lines.append("\n【产业链分层表现（中位数）】")
    for l in analysis["layers"]:
        a = l["agg"]
        lines.append(
            f"- [{l['group']} flow{l['flow']}] {l['name']}："
            f"今日{_pct(a.get('chg_1d'))}，5日{_pct(a.get('chg_5d'))}，20日{_pct(a.get('chg_20d'))}，"
            f"看多信号{a['bull_signals']}/看空信号{a['bear_signals']}")

    lines.append("\n【传导观察】")
    for key, label in [("semiconductor", "半导体主链"), ("power", "电力链")]:
        t = analysis["transmission"][key]
        if t["strongest"] and t["weakest"]:
            lines.append(f"- {label}：最强环节「{t['strongest']['name']}」"
                         f"({_pct(t['strongest']['chg_20d'])})，"
                         f"最弱「{t['weakest']['name']}」({_pct(t['weakest']['chg_20d'])})")
        d = t.get("upstream_vs_downstream")
        if d:
            label_map = {"upstream": "强势偏上游(成本端)",
                         "downstream": "强势偏下游(需求端)",
                         "balanced": "上下游大致均衡"}
            lines.append(f"  方向：{label_map.get(d[0], d[0])}，差值{d[1]:.1f}个百分点")

    lines.append("\n【焦点个股信号】")
    for sym, name, _ in _focus_symbols(chain):
        s = snapshots.get(sym)
        if s and s.get("close") is not None:
            sig = "，".join(f"{x[0]}" for x in s.get("signals", [])) or "无明显信号"
            rsi = f"{s['rsi']:.0f}" if s.get("rsi") is not None else "—"
            lines.append(f"- {name}({sym})：今日{_pct(s.get('chg_1d'))}，"
                         f"RSI{rsi}，信号[{sig}]")

    lines.append("\n请基于以上事实，给出 300 字以内的分析师解读。")
    return "\n".join(lines)


# ---------- 主函数 ----------

def build_report(chain, snapshots, analysis, date_str=None):
    date_str = date_str or datetime.now().strftime("%Y-%m-%d")
    md = [f"# 产业链每日简报 · {date_str}\n"]

    # —— 可选：LLM 分析师解读 ——
    facts = _collect_facts(chain, snapshots, analysis, date_str)
    insight = llm.generate_analysis(facts)
    if insight:
        md.append("## 分析师解读\n")
        md.append("> AI 生成，仅供参考，非投资建议\n")
        md.append(insight + "\n")

    # —— 一、市场总览 ——
    md.append("## 一、市场总览\n")
    for b in chain.get("benchmarks", []):
        s = snapshots.get(b["symbol"])
        note = f" — {b['note']}" if b.get("note") else ""
        if s:
            md.append(f"- **{b['name']}** {_arrow(s.get('chg_1d'))} "
                      f"{_pct(s.get('chg_1d'))}（5日 {_pct(s.get('chg_5d'))}）{note}")
        else:
            md.append(f"- **{b['name']}**：数据缺失{note}")
    md.append("")

    # —— 二、产业链分层热力 ——
    md.append("## 二、产业链分层热力\n")
    md.append("_从下游需求到上游原材料，各层今日/5日/20日表现（中位数）_\n")
    for grp_label, grp in [("半导体主链", "semiconductor"), ("数据中心电力链", "power")]:
        md.append(f"\n**{grp_label}**\n")
        layers = sorted([l for l in analysis["layers"] if l["group"] == grp],
                        key=lambda x: x["flow"])
        for l in layers:
            a = l["agg"]
            sig = ""
            if a["bull_signals"] or a["bear_signals"]:
                sig = f" `多{a['bull_signals']}/空{a['bear_signals']}`"
            md.append(f"- {_arrow(a.get('chg_1d'))} **{l['name']}**："
                      f"{_pct(a.get('chg_1d'))} ｜ 5日 {_pct(a.get('chg_5d'))} ｜ "
                      f"20日 {_pct(a.get('chg_20d'))}{sig}")
    md.append("")

    # —— 三、传导观察 ——
    md.append("## 三、产业链传导观察\n")
    for key, label in [("semiconductor", "半导体主链"), ("power", "电力链")]:
        t = analysis["transmission"][key]
        if t["strongest"] and t["weakest"]:
            md.append(f"- **{label}**：近20日最强环节是「{t['strongest']['name']}」"
                      f"（{_pct(t['strongest']['chg_20d'])}），最弱是「{t['weakest']['name']}」"
                      f"（{_pct(t['weakest']['chg_20d'])}）。")
        d = t.get("upstream_vs_downstream")
        if d:
            hint = {"upstream": "强势集中在**上游**，可能是成本端推动",
                    "downstream": "强势集中在**下游**，可能是需求端拉动",
                    "balanced": "上下游大致均衡"}.get(d[0], "")
            md.append(f"  - {hint}（差 {d[1]:.1f} 个百分点）")
    md.append("\n> 这只是动量分布的提示，成本推动还是需求拉动，需结合财报与基本面才能定论。\n")

    # —— 四、焦点个股 ——
    md.append("## 四、焦点个股\n")
    for sym, name, layer_name in _focus_symbols(chain):
        s = snapshots.get(sym)
        md.append(f"### {name}（{sym}） · {layer_name}")
        if not s or s.get("close") is None:
            md.append("数据缺失\n")
            continue
        md.append(f"- 现价 {s['close']:.2f}｜今日 {_pct(s.get('chg_1d'))}"
                  f"｜5日 {_pct(s.get('chg_5d'))}｜20日 {_pct(s.get('chg_20d'))}")
        bits = []
        if s.get("rsi") is not None:
            bits.append(f"RSI {s['rsi']:.0f}")
        if s.get("macd_hist") is not None:
            bits.append(f"MACD柱 {s['macd_hist']:+.3f}")
        if bits:
            md.append("- " + "｜".join(bits))
        sigs = s.get("signals", [])
        if sigs:
            md.append("- 信号：" + "，".join(f"{x[0]}（{x[2]}）" for x in sigs))
        else:
            md.append("- 信号：无明显信号")
        md.append("")

    # —— 五、风险与提示 ——
    md.append("## 五、风险与提示\n")
    md.append("- 本简报基于**延迟行情**与技术指标，单一信号噪音大，多信号共振才更可信。")
    md.append("- 临近**美联储/欧央行议息、CPI、非农、个股财报**时，技术信号可靠性显著下降，请对照财经日历。")
    md.append("- 欧股（尤其德股）的免费数据偶有误差，重要判断建议交叉验证。")
    md.append("- 以上为信息整合与信号提示，**不构成任何投资建议**，决策与风险由你自行承担。")

    return "\n".join(md)
