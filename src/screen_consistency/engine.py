"""编排引擎：prompt -> LLM -> 解析 -> 严格校验 -> 确定性兜底。

对外只暴露 evaluate() 与 route() 两个函数。任何一步失败都抛 EvaluationError，
由调用方决定是否重试/降级，绝不返回"貌似成功"的结果。
"""
import json
import logging
import re

from . import consistency, prompt, schema, validate
from .llm import MockLLM

log = logging.getLogger(__name__)

_FENCE_RE = re.compile(r"^```[a-zA-Z0-9_-]*\s*|\s*```$", re.MULTILINE)


class EvaluationError(Exception):
    """评估链路失败（重试后仍畸形或后端不可用）。"""


def strip_fences(text: str) -> str:
    """剥离 markdown 代码块；兜底截取首个 { 到最后 } 之间。"""
    text = text.strip()
    if text.startswith("```"):
        text = _FENCE_RE.sub("", text).strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        text = text[start:end + 1]
    return text


def evaluate(standard: str, resume_text: str, llm=None, retries: int = 2) -> dict:
    """对单份（已脱敏）简历按标准评估，返回合规的评估 dict。

    standard: 评估标准文本（Markdown 纯文本）。
    resume_text: 已脱敏简历文本。
    llm: 可调用对象，接收 prompt 返回文本；默认 MockLLM。
    retries: 总尝试次数（含首次）。
    """
    llm = llm or MockLLM()
    message = prompt.build_eval_prompt(standard, resume_text)
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            raw = llm(message)
            result = json.loads(strip_fences(raw))
            validate.validate(result)
            consistency.enforce_all(result)
            return result
        except (ValueError, json.JSONDecodeError, validate.ValidationError, TypeError) as exc:
            last_error = exc
            log.warning("评估第 %d/%d 次失败: %s", attempt, retries, type(exc).__name__)
    raise EvaluationError(f"评估失败（已重试 {retries} 次）: {type(last_error).__name__}") from last_error


def route(standards: list, resume_text: str, llm=None, user_hint: str = "") -> dict | None:
    """在多个评估标准中选择最匹配的一份。返回 {"index", "name"} 或 None。

    user_hint 为员工被反问后补充的岗位说明；员工明确指定但无命中时返回 None
    （反问澄清），绝不擅自改选标准。低置信同样返回 None。
    """
    if not standards:
        return None
    if user_hint:
        hint = user_hint.strip().lower()
        for i, s in enumerate(standards):
            name = s["name"].strip().lower()
            if hint == name or hint in name or name in hint:
                return {"index": i, "name": s["name"]}
        return None
    llm = llm or MockLLM()
    message = prompt.build_route_prompt(standards, resume_text)
    try:
        result = json.loads(strip_fences(llm(message)))
        idx = result.get("index")
        if result.get("matched") and isinstance(idx, int) and 0 <= idx < len(standards):
            if result.get("confidence", "high") == "low":
                return None
            return {"index": idx, "name": standards[idx]["name"]}
    except (ValueError, json.JSONDecodeError, TypeError) as exc:
        log.warning("路由失败: %s", type(exc).__name__)
    return None
