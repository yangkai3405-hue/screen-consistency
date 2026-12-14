"""screen-consistency: 让 LLM 招聘初筛结论可辩护、可复现的轻量评估框架。

仅辅助初筛，不作淘汰依据。默认离线可跑（MockLLM），无第三方运行时依赖。

    from screen_consistency import evaluate
    result = evaluate(standard_text, anonymized_resume_text)
"""
from .engine import EvaluationError, evaluate, route, strip_fences
from .llm import MockLLM, OpenAICompatibleLLM
from .validate import ValidationError

__all__ = [
    "evaluate", "route", "strip_fences", "EvaluationError",
    "MockLLM", "OpenAICompatibleLLM", "ValidationError",
]
__version__ = "0.1.0"
