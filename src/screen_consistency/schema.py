"""输出数据契约：LLM 评估结果必须遵守的字段、维度与枚举。

这是纯数据定义，无 I/O、无外部依赖。所有校验与渲染都以本模块为唯一事实来源，
避免"标准里写一套、代码里判另一套"导致的不一致。
"""

# 六个固定评分维度（顺序即展示顺序）。0-10 分，总分 0-60。
SCORE_DIMS = ("技能匹配", "经验深度", "成果证据", "稳定性", "表达专业度", "教育资质")
SCORE_MIN, SCORE_MAX = 0, 10
TOTAL_MAX = SCORE_MAX * len(SCORE_DIMS)

# 三档结论。语义：证无 ≠ 证有——"通过初筛"只表示未发现不通过理由，
# 不等同于"老板一定认可"，详见 docs/methodology.md。
RECOMMENDATIONS = ("通过初筛", "待定", "不匹配")
# 严重度序号：越大越"通过"，用于封顶（当前 > 上限时才降档）。
# 不匹配=0 < 待定=1 < 通过初筛=2
RECOMMENDATION_RANK = {"不匹配": 0, "待定": 1, "通过初筛": 2}

VALID_RECOMMENDATIONS = set(RECOMMENDATIONS)

# profile 固定子结构
PROFILE_KEYS = {"ability", "experience", "potential", "stability", "tags"}
PROFILE_OBJECT_KEYS = ("ability", "experience", "potential", "stability")

# 必须出现的顶层字段
REQUIRED_KEYS = {
    "scores", "total", "thresholds", "recommendation", "recommendation_reason",
    "profile", "strengths", "concerns", "red_flags", "bonus_points",
    "interview_questions", "to_verify", "summary",
}

# 列表字段：严格 = 至少 1 条且全为字符串；宽松 = 可为空但元素须为字符串
LIST_KEYS_STRICT = ("strengths", "concerns", "interview_questions")
LIST_KEYS_LOOSE = ("red_flags", "bonus_points", "to_verify")
STR_KEYS = ("recommendation_reason", "summary")

# 第 0 层一致性审查触发的规则编号（见 csr.py）
CSR_RULE_IDS = ("R1", "R2", "R3", "R4", "R5")


def output_contract() -> dict:
    """返回给 LLM 的输出契约样例（字段 -> 类型说明）。"""
    return {
        "scores": {dim: "0-10 数值" for dim in SCORE_DIMS},
        "total": "六项之和，0-60",
        "thresholds": [{"item": "标准中的门槛", "status": "满足/部分满足/不满足", "note": "依据"}],
        "recommendation": "/".join(RECOMMENDATIONS) + "，仅供人工复核",
        "recommendation_reason": "依据标准说明",
        "profile": {
            "ability": {}, "experience": {}, "potential": {}, "stability": {},
            "tags": ["有依据的标签；无依据写 信息不足"],
        },
        "strengths": ["优势或证据不足说明"],
        "concerns": ["关注点或证据不足说明"],
        "red_flags": [], "bonus_points": [],
        "interview_questions": ["面试问题"],
        "to_verify": ["待核实项"],
        "summary": "简短总结",
        "csr": {"ledgers": {}, "triggered": [], "verdict_ceiling": "", "answer": ""},
    }
