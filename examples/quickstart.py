"""最小可运行示例：完全离线，不调用任何真实服务。

    python examples/quickstart.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from screen_consistency import evaluate, route  # noqa: E402
from screen_consistency.llm import MockLLM  # noqa: E402

STANDARD = """\
按六维评分；稳定性关注长短与空窗；门槛不满足一票否决。
"""
RESUME = "候选人8年B2B大客户销售，最近一段结束于24个月前。【合成:空窗】"


def main() -> None:
    print("=" * 60)
    print("screen-consistency 离线演示（MockLLM，不联网）")
    print("=" * 60)

    result = evaluate(STANDARD, RESUME, llm=MockLLM())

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
    if "R1" in result.get("csr", {}).get("triggered", []):
        assert result["recommendation"] == "待定"

    catalog = [
        {"name": "区域销售", "content": "一线大客户销售岗位标准"},
        {"name": "销售负责人", "content": "管理岗，要求百人团队"},
    ]
    picked = route(catalog, RESUME, user_hint="区域销售")
    print(f"\n[4] 指定岗位路由 -> {picked}")
    print("\n[OK] 离线链路校验通过")


if __name__ == "__main__":
    main()
