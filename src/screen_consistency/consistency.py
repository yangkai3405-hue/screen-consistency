"""确定性兜底：把"提示词约束不住"的规则改为代码就地改写。

生产回归发现：即使 temperature=0，模型仍偶发把"门槛不满足"判成"待定/通过"。
靠 prompt 禁止无效，故用代码在输出层强制修正。这是本框架最核心的可靠性保证。
"""
import re

from . import schema

# 结论理由中，与新结论矛盾、需要剔除的句子特征
_CONFLICT_RE = re.compile(r"待定|通过初筛|建议推进|封顶|可推进")


def cap_recommendation(result: dict, ceiling: str) -> dict:
    """将结论压到上限 ceiling 及以下（三档序号 0=不匹配 <1=待定 <2=通过）。

    ceiling 来自第 0 层一致性审查；只在结论高于上限时改判，不主动抬高。
    """
    if ceiling not in schema.RECOMMENDATION_RANK:
        return result
    current = result.get("recommendation")
    if schema.RECOMMENDATION_RANK.get(current, 99) > schema.RECOMMENDATION_RANK[ceiling]:
        result["recommendation"] = ceiling
        reason = (result.get("recommendation_reason") or "").strip()
        # 剔除与新结论冲突的分句，避免自相矛盾
        kept = [s for s in re.split(r"(?<=[。；;])", reason) if s and not _CONFLICT_RE.search(s)]
        prefix = f"一致性审查封顶为「{ceiling}」："
        result["recommendation_reason"] = (prefix + "".join(kept)).strip()[:120]
    return result


def enforce_threshold_veto(result: dict) -> dict:
    """门槛出现"不满足"但结论不是"不匹配"时，就地强制改判并清洗矛盾文案。"""
    thresholds = result.get("thresholds") or []
    failed = [t.get("item", "") for t in thresholds if t.get("status") == "不满足"]
    if failed and result.get("recommendation") != "不匹配":
        result["recommendation"] = "不匹配"
        reason = (result.get("recommendation_reason") or "").strip()
        kept = [s for s in re.split(r"(?<=[。；;])", reason) if s and not _CONFLICT_RE.search(s)]
        prefix = "门槛不满足（一票否决）：" + "、".join(failed) + "。"
        result["recommendation_reason"] = (prefix + "".join(kept)).strip()[:120]
    return result


def enforce_all(result: dict) -> dict:
    """按固定顺序施加所有确定性规则。新增规则须显式登记于此，避免遗漏。"""
    enforce_threshold_veto(result)
    csr = result.get("csr") or {}
    ceiling = csr.get("verdict_ceiling", "")
    if ceiling:
        cap_recommendation(result, ceiling)
    return result
