# screen-consistency

**让 LLM 招聘初筛结论可辩护、可复现的轻量评估框架。**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

> ⚠️ **仅辅助初筛，不作淘汰依据。** 本框架不评估真实候选人、不含任何真实简历数据，输出必须经人工复核。

## 为什么有这个项目

开源社区已有成熟的"简历→多维打分"流水线（如 [hiring-agent](https://github.com/interviewstreet/hiring-agent)）。本框架**不重复造打分器**，而是补上这类方案普遍缺失的一层：

> AI 判"通过初筛"，人工复核却否决——落差不是模型不聪明，而是**评估架构缺了一步"简历自己跟自己对照"**。

`screen-consistency` 把这一步做成确定性、可复现、可插拔的第 0 层审查：

1. **一致性审查（CSR）**：评分前强制产出五本账（时间/层级/薪资/业绩/客户），把"推断"变成"算术"；命中硬规则（R1–R5）时给出结论上限。
2. **确定性兜底**：门槛不满足一律强制改判"不匹配"；结论高于 CSR 上限时强制降档——不依赖提示词自觉（`temperature=0` 也不保证确定性）。
3. **可辩护理由**：每条理由必须是"维度 + 简历事实 + 差距"三段式；"简历未提及"不得作为唯一主因。
4. **严格输出契约**：六维 + 总分一致性、字段类型、枚举全部强校验，畸形输出拒绝而非伪装成功。
5. **低置信反问**：多标准路由时，实质摇摆返回 `None` 交由上层澄清，绝不擅自改选标准。

## 核心功能与使用场景

| 功能 | 使用场景 |
|---|---|
| `evaluate()` 单份评估 | 给一份已脱敏简历 + 一份岗位标准，返回合规 JSON |
| `route()` 标准路由 | 多岗位知识库时自动择标或反问澄清 |
| `MockLLM` / `OpenAICompatibleLLM` | 离线演示测试 / 接任意 OpenAI 兼容接口 |
| `standards/` 方法论模板 | 编写自己的岗位标准、复盘不通过理由 |
| `docs/regression.md` | 变更标准或规则后做一致性回归 |

## 快速开始（离线，零依赖）

```bash
git clone https://github.com/yangkai3405-hue/screen-consistency.git
cd screen-consistency
python examples/quickstart.py     # 完全离线，不调用任何服务
python -m pytest -q               # 运行回归测试
```

接入真实 LLM（任何 OpenAI 兼容 `/chat/completions` 接口）：

```python
from screen_consistency import evaluate
from screen_consistency.llm import OpenAICompatibleLLM

llm = OpenAICompatibleLLM(
    base_url="https://your-endpoint/v1",
    api_key="YOUR_KEY",           # 请用环境变量注入，勿硬编码
    model="your-model",
)
result = evaluate(standard_text, anonymized_resume_text, llm=llm)
```

> **送 LLM 前请先脱敏**：本框架不含脱敏模块（姓名/联系方式等需用你的 NER 或规则处理）。评估维度不依赖姓名，但请遵守所在地区的数据保护要求。

## 仓库结构

```
screen-consistency/
├── src/screen_consistency/
│   ├── schema.py        # 数据契约：字段、六维、三档、枚举
│   ├── validate.py      # 严格校验 + 数字容错
│   ├── consistency.py   # 确定性兜底（一票否决 + 结论封顶）
│   ├── csr.py           # 第 0 层一致性审查：五本账 + R1–R5
│   ├── prompt.py        # 提示构造（契约 + 可辩护纪律 + CSR）
│   ├── llm.py           # 可插拔后端：MockLLM / OpenAI 兼容
│   └── engine.py        # 编排：evaluate() / route()
├── standards/           # 通用评估标准与方法论模板（已脱敏）
├── examples/quickstart.py
├── tests/               # 离线回归（无网络、无真实数据）
├── docs/                # 方法论、设计、回归与发布检查
├── LICENSE              # MIT
└── CONTRIBUTING.md
```

## 与同类项目的边界

- `hiring-agent` 等解决"简历→结构化→打分→排序"；本项目解决"结论一致性 + 防假阳性 + 理由可辩护"，二者可叠加使用（把本框架的 CSR prompt 与兜底接到你的打分器之后）。
- 本项目**不是** ATS、不含 OCR、不含向量检索、不含飞书/企业微信接入、不含任何私有知识库。

## 设计原则

第一性原理 + 对抗式审查 + 最小实现：只保留经真实场景回归验证过的组件；规则优先在代码层确定性执行而非提示层寄望模型自觉。详见 [docs/design.md](docs/design.md)。

## 许可与免责

MIT 许可证。本项目按"现状"提供，不保证评估结果的准确性或公平性；不得用作对候选人的自动化淘汰依据。使用方须自行确保合规（个人信息保护、反就业歧视、人工复核）。

---

*如果这个项目帮到了你，请给个 ⭐。*
