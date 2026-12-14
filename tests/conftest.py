"""测试公共配置：把 src 加入 import 路径，使 clone 后无需安装即可 pytest。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
