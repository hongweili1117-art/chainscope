# ============================================================================
#  本地存储  ——  SQLite，单文件数据库，无需安装任何服务
#  存两样东西：行情历史（用于算指标、画图）、每日简报（用于回看）
# ============================================================================
import sqlite3
from datetime import datetime

import pandas as pd

from config import settings


def _conn():
    return sqlite3.connect(settings.DB_PATH)


def init_db():
    """建表（已存在则跳过）"""
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS prices(
                symbol TEXT, date TEXT,
                open REAL, high REAL, low REAL, close REAL, volume REAL,
                PRIMARY KEY(symbol, date)
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS reports(
                date TEXT PRIMARY KEY, created_at TEXT,
                content_md TEXT, content_html TEXT
            )""")


def _f(x):
    """安全转 float，NaN/异常转 None"""
    try:
        if pd.isna(x):
            return None
        return float(x)
    except Exception:
        return None


def save_prices(symbol, df):
    """存行情，主键冲突则覆盖（实现增量更新）"""
    rows = []
    for dt, r in df.iterrows():
        ds = pd.Timestamp(dt).strftime("%Y-%m-%d")
        rows.append((symbol, ds, _f(r.get("open")), _f(r.get("high")),
                     _f(r.get("low")), _f(r.get("close")), _f(r.get("volume"))))
    with _conn() as c:
        c.executemany(
            "INSERT OR REPLACE INTO prices"
            "(symbol,date,open,high,low,close,volume) VALUES(?,?,?,?,?,?,?)", rows)


def load_prices(symbol):
    """读某标的的全部行情，返回以日期为索引的 DataFrame"""
    with _conn() as c:
        df = pd.read_sql_query(
            "SELECT date,open,high,low,close,volume FROM prices "
            "WHERE symbol=? ORDER BY date", c, params=(symbol,))
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")


def save_report(date_str, content_md, content_html=""):
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO reports(date,created_at,content_md,content_html) "
            "VALUES(?,?,?,?)",
            (date_str, datetime.now().isoformat(timespec="seconds"),
             content_md, content_html))


def load_latest_report():
    with _conn() as c:
        cur = c.execute(
            "SELECT date,created_at,content_md,content_html "
            "FROM reports ORDER BY date DESC LIMIT 1")
        row = cur.fetchone()
    if not row:
        return None
    return {"date": row[0], "created_at": row[1],
            "content_md": row[2], "content_html": row[3]}


def count_prices():
    """统计已存的行情条数与标的数（用于自检）"""
    with _conn() as c:
        n = c.execute("SELECT COUNT(*) FROM prices").fetchone()[0]
        k = c.execute("SELECT COUNT(DISTINCT symbol) FROM prices").fetchone()[0]
    return n, k
