"""仓库范围守卫：本仓库只保留评估逻辑，不携带业务知识库。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_legacy_knowledge_base_assets_are_absent():
    assert not (ROOT / "standards").exists()
    assert not (ROOT / "docs").exists()
    assert not (ROOT / "tests" / "data").exists()
