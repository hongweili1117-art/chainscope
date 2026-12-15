# ============================================================================
#  技术指标与信号  ——  全部手算，只依赖 pandas/numpy（最稳，不怕库兼容问题）
#  这一层是「确定性」的：同样的输入永远得到同样的数字
# ============================================================================
import numpy as np
import pandas as pd

from config import settings as S


# ---------- 基础指标 ----------

def ema(series, span):
    return series.ewm(span=span, adjust=False).mean()


def sma(series, n):
    return series.rolling(n).mean()


def rsi(series, n):
    """Wilder 平滑的 RSI"""
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / n, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / n, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def macd(series):
    line = ema(series, S.MACD_FAST) - ema(series, S.MACD_SLOW)
    signal = ema(line, S.MACD_SIGNAL)
    return line, signal, line - signal


def compute_indicators(df):
    """输入 OHLCV，输出附带全部指标列的 DataFrame"""
    out = df.copy()
    close = out["close"]
    out["ma_short"] = sma(close, S.MA_SHORT)
    out["ma_long"] = sma(close, S.MA_LONG)
    out["rsi"] = rsi(close, S.RSI_PERIOD)
    line, sig, hist = macd(close)
    out["macd"], out["macd_signal"], out["macd_hist"] = line, sig, hist
    mid = sma(close, S.BOLL_PERIOD)
    std = close.rolling(S.BOLL_PERIOD).std()
    out["boll_mid"] = mid
    out["boll_up"] = mid + S.BOLL_STD * std
    out["boll_low"] = mid - S.BOLL_STD * std
    if "volume" in out.columns:
        out["vol_ma"] = sma(out["volume"], S.VOL_MA)
    return out


# ---------- 工具 ----------

def _v(x):
    try:
        return None if pd.isna(x) else float(x)
    except Exception:
        return None


def _ok(x):
    return x is not None and not (isinstance(x, float) and np.isnan(x))


# ---------- 信号检测 ----------

def detect_signals(df):
    """
    返回信号列表，每个信号是 (名称, 方向, 说明)
    方向：bull=偏多  bear=偏空  neutral=中性提示
    纪律：单个信号噪音大，这里只「检测」，含义留给上层综合判断
    """
    sigs = []
    if df is None or len(df) < 2:
        return sigs
    last, prev = df.iloc[-1], df.iloc[-2]

    # 均线金叉 / 死叉
    if all(_ok(x) for x in [last.get("ma_short"), last.get("ma_long"),
                            prev.get("ma_short"), prev.get("ma_long")]):
        if prev["ma_short"] <= prev["ma_long"] and last["ma_short"] > last["ma_long"]:
            sigs.append(("金叉", "bull", f"MA{S.MA_SHORT}上穿MA{S.MA_LONG}"))
        elif prev["ma_short"] >= prev["ma_long"] and last["ma_short"] < last["ma_long"]:
            sigs.append(("死叉", "bear", f"MA{S.MA_SHORT}下穿MA{S.MA_LONG}"))

    # RSI 超买 / 超卖
    r = last.get("rsi")
    if _ok(r):
        if r >= S.RSI_OVERBOUGHT:
            sigs.append(("超买", "bear", f"RSI={r:.0f}"))
        elif r <= S.RSI_OVERSOLD:
            sigs.append(("超卖", "bull", f"RSI={r:.0f}"))

    # 布林带突破
    c = last.get("close")
    if _ok(c) and _ok(last.get("boll_up")) and c > last["boll_up"]:
        sigs.append(("破上轨", "neutral", "突破布林上轨"))
    if _ok(c) and _ok(last.get("boll_low")) and c < last["boll_low"]:
        sigs.append(("破下轨", "neutral", "跌破布林下轨"))

    # MACD 柱翻转
    if _ok(last.get("macd_hist")) and _ok(prev.get("macd_hist")):
        if prev["macd_hist"] <= 0 < last["macd_hist"]:
            sigs.append(("MACD金叉", "bull", "柱状图翻红"))
        elif prev["macd_hist"] >= 0 > last["macd_hist"]:
            sigs.append(("MACD死叉", "bear", "柱状图翻绿"))

    # 放量
    if _ok(last.get("volume")) and _ok(last.get("vol_ma")) and last["vol_ma"] > 0:
        ratio = last["volume"] / last["vol_ma"]
        if ratio > S.VOL_SPIKE_RATIO:
            sigs.append(("放量", "neutral", f"量为均量{ratio:.1f}倍"))

    return sigs


def latest_snapshot(df_ind):
    """取最新一行的关键指标 + 多周期涨跌幅 + 信号，打包成一张「事实卡」"""
    if df_ind is None or df_ind.empty or len(df_ind) < 2:
        return None
    last, prev = df_ind.iloc[-1], df_ind.iloc[-2]
    close = df_ind["close"]

    def pct(days):
        if len(close) > days:
            base = close.iloc[-1 - days]
            if _ok(base) and base != 0:
                return (close.iloc[-1] / base - 1) * 100
        return None

    snap = {
        "close": _v(last.get("close")),
        "prev_close": _v(prev.get("close")),
        "rsi": _v(last.get("rsi")),
        "ma_short": _v(last.get("ma_short")),
        "ma_long": _v(last.get("ma_long")),
        "macd": _v(last.get("macd")),
        "macd_signal": _v(last.get("macd_signal")),
        "macd_hist": _v(last.get("macd_hist")),
        "boll_up": _v(last.get("boll_up")),
        "boll_low": _v(last.get("boll_low")),
        "vol": _v(last.get("volume")),
        "vol_ma": _v(last.get("vol_ma")),
    }
    for d in S.MOMENTUM_DAYS:
        snap[f"chg_{d}d"] = pct(d)
    snap["signals"] = detect_signals(df_ind)
    return snap
