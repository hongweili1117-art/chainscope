# ============================================================================
#  数据获取  ——  封装 yfinance，对外提供统一接口
#  以后想换数据源（Twelve Data / Stooq），只改这个文件，别处不受影响
# ============================================================================
import time
import pandas as pd
import yaml
import yfinance as yf

from config import settings


def load_chain():
    """读取产业链定义文件"""
    with open(settings.CHAIN_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def collect_symbols(chain, include_benchmarks=True):
    """从产业链定义里提取所有标的代码，去重保序"""
    syms = []
    if include_benchmarks:
        syms += [b["symbol"] for b in chain.get("benchmarks", [])]
    for layer in chain.get("layers", []):
        syms += [t["symbol"] for t in layer.get("tickers", [])]
    seen, out = set(), []
    for s in syms:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def _normalize(df):
    """统一列名为小写，只保留 OHLCV"""
    df = df.rename(columns={c: str(c).lower() for c in df.columns})
    keep = [c for c in ["open", "high", "low", "close", "volume"] if c in df.columns]
    df = df[keep].copy()
    df = df.dropna(how="all")
    df.index.name = "date"
    return df


def fetch_history(symbols, period=None, batch_size=12, pause=1.0):
    """
    批量拉取历史日线行情。
    返回 (result, failed)：result = {symbol: DataFrame}，failed = 拉取失败的代码列表
    分批 + 间隔，降低被限流的概率；单个标的失败不影响其他。
    """
    period = period or settings.HISTORY_PERIOD
    result, failed = {}, []

    for i in range(0, len(symbols), batch_size):
        batch = symbols[i:i + batch_size]
        try:
            data = yf.download(
                batch, period=period, group_by="ticker",
                auto_adjust=True, progress=False, threads=True,
            )
        except Exception:
            failed += batch
            time.sleep(pause)
            continue

        if data is None or len(data) == 0:
            failed += batch
            time.sleep(pause)
            continue

        # 多标的返回 MultiIndex 列；单标的返回普通列
        if isinstance(data.columns, pd.MultiIndex):
            available = set(data.columns.get_level_values(0))
            for s in batch:
                if s in available:
                    sub = _normalize(data[s])
                    if not sub.empty and "close" in sub.columns and sub["close"].notna().any():
                        result[s] = sub
                    else:
                        failed.append(s)
                else:
                    failed.append(s)
        else:
            sub = _normalize(data)
            if not sub.empty and len(batch) == 1:
                result[batch[0]] = sub
            else:
                failed += [s for s in batch if s not in result]

        time.sleep(pause)

    return result, failed
