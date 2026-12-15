# ============================================================================
#  全局配置  ——  所有可调参数集中在这里，改这一个文件即可
# ============================================================================
import os

# ---- 路径 ----
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "chainscope.db")          # SQLite 数据库
CHAIN_FILE = os.path.join(BASE_DIR, "config", "supply_chains.yaml")
REPORT_DIR = os.path.join(BASE_DIR, "reports")             # 历史简报存档

# ---- 数据获取 ----
HISTORY_PERIOD = "1y"      # 每次拉取的历史长度（够算 MA60/年内涨跌）
TIMEZONE = "Europe/Berlin" # 你在柏林，展示时间用这个时区

# ---- 技术指标参数 ----
MA_SHORT = 20              # 短期均线
MA_LONG = 60              # 长期均线
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BOLL_PERIOD = 20
BOLL_STD = 2.0
VOL_MA = 20               # 成交量均量周期

# ---- 信号阈值 ----
RSI_OVERBOUGHT = 70       # RSI 超买线
RSI_OVERSOLD = 30        # RSI 超卖线
VOL_SPIKE_RATIO = 1.5     # 成交量超过均量这个倍数算「放量」

# ---- 产业链分析 ----
MOMENTUM_DAYS = [1, 5, 20]   # 计算 1日/5日/20日涨跌幅，观察不同周期
LAYER_AGG = "median"         # 每层用中位数还是均值聚合（median 更抗极端值）

# ============================================================================
#  可选：LLM 智能简报（不配也能跑，只是简报是规则生成的纯事实版）
# ============================================================================
#  想要更有洞察的自然语言分析时，填下面的配置。推荐 DeepSeek（便宜）。
#  ★ 不要把密钥写死在这里提交到任何地方，用环境变量更安全：
#       export CHAINSCOPE_LLM_KEY="你的key"
# ----------------------------------------------------------------------------
LLM_ENABLED = bool(os.environ.get("CHAINSCOPE_LLM_KEY"))   # 有 key 才启用
LLM_API_KEY = os.environ.get("CHAINSCOPE_LLM_KEY", "")
LLM_BASE_URL = os.environ.get("CHAINSCOPE_LLM_URL", "https://api.deepseek.com/v1")
LLM_MODEL = os.environ.get("CHAINSCOPE_LLM_MODEL", "deepseek-chat")
LLM_TEMPERATURE = 0.3      # 低温度=更稳健，少胡说
