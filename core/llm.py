# ============================================================================
#  LLM 接口（可选）  ——  这是「推理层」，只负责综合判断与自然语言表达
#  没配 API key 时整段跳过，系统照常出规则版简报，不花一分钱
#  默认走 DeepSeek（便宜、OpenAI 兼容）。想用 Claude 改 settings 里的 URL 与下方格式
# ============================================================================
import requests

from config import settings as S


SYSTEM_PROMPT = """你是一位谨慎、不夸大的产业链投资分析师。必须遵守：
1. 只能基于用户给你的「事实数据」分析，绝不编造数据里没有的价格或数字。
2. 不确定的地方要明说，禁止「必涨」「必跌」「一定」这类绝对表述。
3. 你的产出是情境分析与风险提示，不是买卖指令，更不是投资建议。
4. 用简体中文，写密集的散文段落，不要罗列要点符号。
5. 控制在 300 字以内，抓最重要的两三点。

分析时重点看：产业链各层的相对强弱说明了什么（上游原材料强而下游弱→偏成本推动；
下游需求强而上游弱→偏需求拉动）；上下游传导的迹象；焦点个股的信号组合是否相互印证；
以及当前最值得警惕的风险。"""


def generate_analysis(facts_text):
    """有 key 才调用；返回分析文本或 None"""
    if not S.LLM_ENABLED:
        return None
    try:
        resp = requests.post(
            f"{S.LLM_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {S.LLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": S.LLM_MODEL,
                "temperature": S.LLM_TEMPERATURE,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": facts_text},
                ],
            },
            timeout=90,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"（LLM 分析未能生成：{e}。不影响下方规则版简报。）"
