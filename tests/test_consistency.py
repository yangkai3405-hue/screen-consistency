"""确定性兜底：门槛一票否决 + CSR 结论上限，必须由代码强制而非提示词自觉。"""
import pytest

from screen_consistency.consistency import (
    cap_recommendation, enforce_all, enforce_threshold_veto,
)


def base_result(recommendation="通过初筛"):
    return {
        "recommendation": recommendation,
        "recommendation_reason": "能力达标，建议推进；整体表现良好。",
        "thresholds": [],
    }


def test_threshold_veto_forces_mismatch():
    r = base_result("通过初筛")
    r["thresholds"] = [{"item": "百人团队", "status": "不满足"}]
    enforce_threshold_veto(r)
    assert r["recommendation"] == "不匹配"
    assert "百人团队" in r["recommendation_reason"]
    assert "建议推进" not in r["recommendation_reason"]


def test_threshold_veto_noop_when_satisfied():
    r = base_result("通过初筛")
    r["thresholds"] = [{"item": "学历", "status": "满足"}]
    enforce_threshold_veto(r)
    assert r["recommendation"] == "通过初筛"


def test_cap_recommendation_only_lowers():
    r = base_result("通过初筛")
    cap_recommendation(r, "待定")
    assert r["recommendation"] == "待定"
    cap_recommendation(r, "通过初筛")  # 不得抬高
    assert r["recommendation"] == "待定"


def test_cap_on_already_lower_is_noop():
    r = base_result("不匹配")
    cap_recommendation(r, "待定")
    assert r["recommendation"] == "不匹配"


def test_enforce_all_applies_csr_ceiling():
    r = base_result("通过初筛")
    r["csr"] = {"verdict_ceiling": "待定", "triggered": ["R1"]}
    enforce_all(r)
    assert r["recommendation"] == "待定"
