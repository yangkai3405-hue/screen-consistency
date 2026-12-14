"""最小可运行示例：完全离线，不调用任何真实服务。

    python examples/quickstart.py

演示三件事：
1. 默认 MockLLM 离线产出合规 JSON；
2. CSR 命中空窗规则后，结论被确定性兜底从"通过"降到"待定"；
3. 接真实 LLM 只需替换一个后端对象（见文件底部注释）。
"""
import json
import sys
from pathlib import Path

# 允许 clone 后直接运行，无需 pip install
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from screen_consistency import evaluate, route  # noqa: E402
from screen_consistency.llm import MockLLM  # noqa: E402

STANDARD_PATH = ROOT / "standards" / "evaluation_template.md"
RESUME_SAMPLE = ROOT / "tests" / "data" / "synthetic_resume_gap.md"

# 合成简历里带哨兵词【合成:空窗】，触发 CSR 的 R1 空窗规则
RESUME = RESUME_SAMPLE.read_text(encoding="utf-8") if RESUME_SAMPLE.exists() else (
    "候选人8年B2B大客户销售，最近一段结束于24个月前。【合成:空窗】"
)


def main() -> None:
    standard = STANDARD_PATH.read_text(encoding="utf-8")

    print("=" * 60)
    print("screen-consistency 离线演示（MockLLM，不联网、不评估真实候选人）")
    print("=" * 60)

    result = evaluate(standard, RESUME, llm=MockLLM())

    print("\n[1] 六维与总分")
    print(json.dumps(result["scores"], ensure_ascii=False, indent=2))
    print(f"total = {result['total']}")

    print("\n[2] 第 0 层一致性审查 CSR")
    print(json.dumps(result.get("csr", {}), ensure_ascii=False, indent=2))

    print("\n[3] 最终结论（已被确定性兜底修正）")
    print(f"recommendation = {result['recommendation']}")
    print(f"reason = {result['recommendation_reason']}")

    assert result["recommendation"] in ("通过初筛", "待定", "不匹配")
    assert result["total"] == sum(result["scores"].values())
    # 命中 R1 时空窗上限为待定，兜底必须生效
    if "R1" in result.get("csr", {}).get("triggered", []):
        assert result["recommendation"] == "待定"
    print("\n[OK] 离线链路校验通过")

    # --- 多标准路由演示 ---
    catalog = [
        {"name": "区域销售", "content": "一线大客户销售岗位标准"},
        {"name": "销售负责人", "content": "管理岗，要求百人团队"},
    ]
    picked = route(catalog, RESUME, user_hint="区域销售")
    print(f"\n[4] 指定岗位路由 -> {picked}")

    # --- 接真实 LLM 的替换方式（取消注释即可，需填自己的 Key）---
    # from screen_consistency.llm import OpenAICompatibleLLM
    # real = OpenAICompatibleLLM(
    #     base_url="https://your-openai-compatible-endpoint/v1",
    #     api_key="YOUR_KEY",
    #     model="your-model",
    # )
    # result = evaluate(standard, RESUME, llm=real)


if __name__ == "__main__":
    main()
