"""严格校验：畸形输出必须被拒绝，数字字符串须容错还原。"""
import copy

import pytest

from screen_consistency import schema
from screen_consistency.validate import ValidationError, coerce_number, validate


def valid_result():
    scores = {dim: 7 for dim in schema.SCORE_DIMS}
    return {
        "scores": scores, "total": 42,
        "thresholds": [{"item": "学历", "status": "满足", "note": "统招本科"}],
        "recommendation": "待定", "recommendation_reason": "需核实稳定性",
        "profile": {"ability": {"summary": "强"}, "experience": {"summary": "相关"},
                    "potential": {"summary": "中"}, "stability": {"summary": "待核实"},
                    "tags": ["B2B", "KA"]},
        "strengths": ["大客户经验"], "concerns": ["空窗待核实"],
        "red_flags": [], "bonus_points": [],
        "interview_questions": ["离职原因?"], "to_verify": ["真实收入"],
        "summary": "可进入电话核实",
    }


def test_valid_result_passes():
    assert validate(valid_result())["total"] == 42


def test_numeric_string_is_coerced():
    assert coerce_number("6") == 6
    assert coerce_number("6.5") == 6.5
    assert coerce_number("6分") == "6分"
    result = valid_result()
    result["scores"]["技能匹配"] = "7"
    result["total"] = "42"
    assert validate(result)["scores"]["技能匹配"] == 7


def test_bool_is_not_a_score():
    result = valid_result()
    result["scores"]["技能匹配"] = True
    with pytest.raises(ValidationError):
        validate(result)


def test_total_must_equal_sum():
    result = valid_result()
    result["total"] = 41
    with pytest.raises(ValidationError):
        validate(result)


def test_dimension_set_is_fixed():
    result = valid_result()
    del result["scores"]["稳定性"]
    with pytest.raises(ValidationError):
        validate(result)
    result = valid_result()
    result["scores"]["额外维度"] = 5
    with pytest.raises(ValidationError):
        validate(result)


def test_recommendation_enum():
    result = valid_result()
    result["recommendation"] = "强烈推荐"
    with pytest.raises(ValidationError):
        validate(result)


def test_strict_list_must_be_nonempty():
    result = valid_result()
    result["strengths"] = []
    with pytest.raises(ValidationError):
        validate(result)


def test_missing_required_field():
    result = valid_result()
    del result["summary"]
    with pytest.raises(ValidationError):
        validate(result)


def test_invalid_csr_triggered():
    result = valid_result()
    result["csr"] = {"triggered": ["R9"], "verdict_ceiling": ""}
    with pytest.raises(ValidationError):
        validate(result)
