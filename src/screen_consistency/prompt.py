"""评估 prompt 构造：把数据契约 + 可辩护纪律 + CSR 规则拼成一条提示。"""
import json

from . import csr, schema


def build_eval_prompt(standard: str, resume_text: str, max_resume_chars: int = 12000) -> str:
    """构造严格输出 JSON 的评估提示。standard/resume 均为已脱敏文本。"""
    contract = json.dumps(schema.output_contract(), ensure_ascii=False)
    return (
        "你是招聘初筛助手。请严格按《评估标准》评估《简历》，只输出符合末尾契约的 JSON，不要输出其他内容。\n\n"
        "【可辩护纪律（必须遵守）】\n"
        "- strengths/concerns/red_flags/bonus_points 各最多 3 条，每条不超过 40 字，只写有依据的判断\n"
        "- interview_questions 最多 3 条（每条不超过 50 字）；to_verify 最多 3 条（每条不超过 30 字）\n"
        "- summary 不超过 60 字；recommendation_reason 不超过 80 字\n"
        "- profile.tags 最多 5 个（每个不超过 6 字）；画像各字段短语化\n"
        "- 不通过/待定理由必须含「维度名 + 简历事实引用 + 差距描述」三段；无事实引用的结论禁止生成\n"
        "- 「简历未提及」不得作为待定/不匹配的唯一主因；证据不足给中性结论并列入 to_verify\n"
        "- 标准未定义门槛时不要自设阈值；缺失信息标「简历未提供」\n\n"
        + csr.rules_prompt_block()
        + "\n【输出契约】替换类型说明为实际值，这是格式约束、不新增评分政策：\n"
        + contract
        + "\n\n《评估标准》\n"
        + standard
        + "\n\n《简历（已脱敏）》\n"
        + resume_text[:max_resume_chars]
    )


def build_route_prompt(standards: list, resume_text: str) -> str:
    """多分类场景下的标准路由提示。低置信返回 matched=false 由上层反问澄清。"""
    catalog = "\n".join(
        f"[{i}] {s['name']}\n{s['content'][:600]}" for i, s in enumerate(standards)
    )
    return (
        "你是标准路由器。根据简历内容判断应使用哪份评估标准：\n"
        "- 按简历主体经历与职级轨迹就近选择。意向宽泛（如「销售管理岗」）本身不构成低置信。\n"
        "- 只有当简历在两个及以上分类间实质摇摆、无法按职级与经历主体区分时，"
        "输出 {\"matched\": true, \"index\": 最可能序号, \"confidence\": \"low\"}。\n"
        "- 分类明确时输出 {\"matched\": true, \"index\": 序号, \"confidence\": \"high\"}。\n"
        "- 都不匹配或信息严重不足时输出 {\"matched\": false, \"index\": -1}。\n"
        "只输出 JSON。\n\n"
        f"《候选分类》\n{catalog}\n\n《简历（已脱敏）》\n{resume_text[:6000]}"
    )
