"""LLM 后端抽象：可插拔，默认离线 mock，zero 运行时依赖。

生产可用任何 OpenAI 兼容 /chat/completions 接口；测试与演示用 MockLLM，
不发任何网络请求。这样 GitHub 上任何人 clone 后即可离线跑通全流程。
"""
import json

_KEY_QUESTION = "为什么出现在市场上、为什么投这个岗"


class MockLLM:
    """离线假后端：产出结构合法、含 CSR 结论的评估 JSON。

    仅供演示与测试。它不评估真实候选人，输出为确定性合成结果。
    gap=None 时按简历中的哨兵词「【合成:空窗】」判定是否触发 R1，
    便于测试用例精确控制；也可显式传 gap=True/False。
    """

    def __init__(self, fail_first_n: int = 0, gap: bool | None = None):
        self.fail_first_n = fail_first_n
        self.gap = gap
        self.calls = 0

    def __call__(self, prompt: str) -> str:
        self.calls += 1
        if self.calls <= self.fail_first_n:
            # 模拟一次畸形输出，验证上层重试
            return '{"broken": '
        gap = self.gap if self.gap is not None else "【合成:空窗】" in prompt
        scores = {
            "技能匹配": 8, "经验深度": 7, "成果证据": 8,
            "稳定性": 3 if gap else 8, "表达专业度": 7, "教育资质": 8,
        }
        total = sum(scores.values())
        recommendation = "通过初筛"
        csr = {"ledgers": {}, "triggered": [], "verdict_ceiling": "", "answer": _KEY_QUESTION}
        if gap:
            csr["triggered"] = ["R1"]
            csr["verdict_ceiling"] = "待定"
        result = {
            "scores": scores, "total": total,
            "thresholds": [{"item": "示例门槛", "status": "满足", "note": "合成样例"}],
            "recommendation": recommendation,
            "recommendation_reason": "未发现不通过理由（合成样例，仅供演示）",
            "profile": {
                "ability": {"summary": "较强", "evidence": "合成样例"},
                "experience": {"summary": "相关", "evidence": "合成样例"},
                "potential": {"summary": "尚可", "evidence": "合成样例"},
                "stability": {"summary": "需核实", "evidence": "合成样例"},
                "tags": ["合成样例", "可辩护"],
            },
            "strengths": ["证据充分（合成）"],
            "concerns": ["需人工复核（合成）"],
            "red_flags": [], "bonus_points": [],
            "interview_questions": ["请核实最近一段离职原因"],
            "to_verify": ["真实收入与离职原因"],
            "summary": "合成演示结果，不作真实判断",
            "csr": csr,
        }
        return "```json\n" + json.dumps(result, ensure_ascii=False) + "\n```"


class OpenAICompatibleLLM:
    """OpenAI 兼容 /chat/completions 后端。仅用标准库 urllib，无第三方依赖。"""

    def __init__(self, base_url: str, api_key: str, model: str,
                 timeout: int = 60, extra_payload: dict | None = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.extra_payload = extra_payload or {}

    def __call__(self, prompt: str) -> str:
        import urllib.error
        import urllib.request

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": 32768,
        }
        payload.update(self.extra_payload)
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]
