"""严格校验 LLM 输出结构；畸形输出一律拒绝，不生成貌似成功的评估。

这是从生产链路抽取、经回归验证的确定性组件。要点：
- 数字字符串（"6"、"36"）容错还原，但不接受 "6分" 之类；bool 不算分数。
- total 必须等于六维之和；维度不得增删；结论枚举合法。
- 任何校验失败抛 ValidationError，由上层决定重试。
"""
import re

from . import schema


class ValidationError(ValueError):
    """LLM 输出不符合数据契约。"""


def coerce_number(value):
    """把模型偶发输出的数字字符串还原为数值，其余原样返回交由后续校验。"""
    if isinstance(value, str):
        text = value.strip()
        if re.fullmatch(r"-?\d+", text):
            return int(text)
        if re.fullmatch(r"-?\d+\.\d+", text):
            return float(text)
    return value


def validate(result) -> dict:
    """就地校验并规范化 result；失败抛 ValidationError。返回同一对象。"""
    if not isinstance(result, dict):
        raise ValidationError("LLM 输出不是 JSON 对象")

    missing = schema.REQUIRED_KEYS - result.keys()
    if missing:
        raise ValidationError(f"LLM 输出缺少字段: {sorted(missing)}")

    # ---- 六维评分 ----
    scores = result["scores"]
    if not isinstance(scores, dict):
        raise ValidationError("scores 不是对象")
    dims = set(scores)
    missing_dims = set(schema.SCORE_DIMS) - dims
    extra_dims = dims - set(schema.SCORE_DIMS)
    if missing_dims or extra_dims:
        raise ValidationError(f"scores 维度不符: 缺 {sorted(missing_dims)} 多 {sorted(extra_dims)}")

    total = 0
    for dim in schema.SCORE_DIMS:
        value = scores[dim] = coerce_number(scores[dim])
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValidationError(f"scores[{dim}] 不是数值: {type(value).__name__}")
        if not (schema.SCORE_MIN <= value <= schema.SCORE_MAX):
            raise ValidationError(f"scores[{dim}] 超出 0-10: {value}")
        total += value

    # ---- 总分 ----
    declared_total = result["total"] = coerce_number(result["total"])
    if isinstance(declared_total, bool) or not isinstance(declared_total, (int, float)):
        raise ValidationError("total 不是数值")
    if not (0 <= declared_total <= schema.TOTAL_MAX):
        raise ValidationError(f"total 超出 0-{schema.TOTAL_MAX}: {declared_total}")
    if abs(declared_total - total) > 1e-9:
        raise ValidationError(f"total({declared_total}) 与六维之和({total})不一致")

    # ---- 结论 ----
    if result.get("recommendation") not in schema.VALID_RECOMMENDATIONS:
        raise ValidationError(f"recommendation 非法: {result.get('recommendation')!r}")

    # ---- profile ----
    profile = result.get("profile")
    if not isinstance(profile, dict) or schema.PROFILE_KEYS - profile.keys():
        raise ValidationError("profile 结构不完整")
    for sub in schema.PROFILE_OBJECT_KEYS:
        if not isinstance(profile.get(sub), dict):
            raise ValidationError(f"profile.{sub} 不是对象")
    tags = profile.get("tags")
    if not isinstance(tags, list) or not tags or not all(isinstance(x, str) for x in tags):
        raise ValidationError("profile.tags 必须是非空字符串列表")

    # ---- 列表与字符串字段 ----
    for key in schema.LIST_KEYS_STRICT:
        value = result[key]
        if not isinstance(value, list) or not value or not all(isinstance(x, str) for x in value):
            raise ValidationError(f"{key} 必须是非空字符串列表")
    for key in schema.LIST_KEYS_LOOSE:
        value = result.get(key, [])
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            raise ValidationError(f"{key} 必须是字符串列表")
        result[key] = value
    for key in schema.STR_KEYS:
        if key in result and not isinstance(result[key], str):
            raise ValidationError(f"{key} 必须是字符串")

    # ---- 门槛核验 ----
    thresholds = result["thresholds"]
    if not isinstance(thresholds, list) or not all(
        isinstance(x, dict)
        and isinstance(x.get("item", ""), str)
        and isinstance(x.get("status", ""), str)
        for x in thresholds
    ):
        raise ValidationError("thresholds 结构非法")

    # ---- 第 0 层 CSR 可选字段（存在才校验，缺失不强制）----
    csr = result.get("csr")
    if csr is not None:
        if not isinstance(csr, dict):
            raise ValidationError("csr 必须是对象")
        triggered = csr.get("triggered", [])
        if not isinstance(triggered, list) or not all(x in schema.CSR_RULE_IDS for x in triggered):
            raise ValidationError(f"csr.triggered 只能包含 {schema.CSR_RULE_IDS}")
        ceiling = csr.get("verdict_ceiling", "")
        if ceiling and ceiling not in schema.RECOMMENDATIONS:
            raise ValidationError(f"csr.verdict_ceiling 非法: {ceiling!r}")

    return result
