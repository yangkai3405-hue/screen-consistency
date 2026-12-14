"""端到端引擎：离线可跑、重试生效、CSR 降档、低置信路由反问。"""
import pytest

from screen_consistency import evaluate, route, EvaluationError
from screen_consistency.llm import MockLLM

STANDARD = "按六维评分；稳定性关注长短与空窗；门槛不满足一票否决。"

RESUME_CLEAN = "候选人8年B2B销售，稳定在职至今，带8人团队，业绩可具名。"
RESUME_GAP = "候选人8年销售经验，最近一段结束于24个月前。【合成:空窗】"


def test_offline_evaluate_clean():
    result = evaluate(STANDARD, RESUME_CLEAN, llm=MockLLM(gap=False))
    assert result["recommendation"] == "通过初筛"
    assert result["total"] == sum(result["scores"].values())


def test_offline_evaluate_gap_is_capped():
    result = evaluate(STANDARD, RESUME_GAP, llm=MockLLM(gap=True))
    # MockLLM 给"通过初筛"，但 CSR R1 上限"待定"，兜底须强制降档
    assert result["recommendation"] == "待定"
    assert "R1" in result["csr"]["triggered"]


def test_retry_on_malformed_output():
    # 第一次返回畸形 JSON，第二次成功
    result = evaluate(STANDARD, RESUME_CLEAN, llm=MockLLM(fail_first_n=1, gap=False), retries=2)
    assert result["total"] == sum(result["scores"].values())


def test_exhausted_retries_raise():
    with pytest.raises(EvaluationError):
        evaluate(STANDARD, RESUME_CLEAN, llm=MockLLM(fail_first_n=99), retries=2)


def test_route_user_hint_wins():
    standards = [{"name": "销售总监", "content": "管理岗"}, {"name": "大客户销售", "content": "一线岗"}]
    assert route(standards, RESUME_CLEAN, user_hint="大客户销售")["index"] == 1


def test_route_unmatched_hint_returns_none():
    standards = [{"name": "销售总监", "content": "管理岗"}]
    assert route(standards, RESUME_CLEAN, user_hint="不存在的岗位") is None


def test_strip_fences():
    from screen_consistency import strip_fences
    assert strip_fences('```json\n{"a": 1}\n```') == '{"a": 1}'
    assert strip_fences('前言 {"a": 1} 后记') == '{"a": 1}'
