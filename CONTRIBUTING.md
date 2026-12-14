# 贡献指南

欢迎贡献。本项目刻意保持轻量，请遵循"最小实现"原则。

## 开发环境

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
python examples/quickstart.py
```

无第三方运行时依赖；开发依赖仅 `pytest`。

## 贡献类型

- **Bug 修复**：附一个能复现问题的测试用例，先让其失败，再修复让其通过。
- **新硬规则（R6+）**：必须同时给出①触发条件②处置动作③误杀风险与缓解④合成回归用例④`csr.py` 与 `schema.py` 的同步更新。只加规则不加回归的 PR 不予合并。
- **标准/文档**：只接受通用内容；不得包含任何真实企业、客户、候选人信息。

## 硬性约束（不可协商）

1. **不得引入受保护特征作为扣分项**（年龄、性别、籍贯、婚育、政治面貌等）。
2. **不得提交真实简历、真实候选人姓名或可识别信息**。测试一律用 `tests/data/` 下的合成样本。
3. **规则优先在代码层确定性执行**，不要只写进 prompt。
4. **修改输出契约字段名**须同步 `schema.py`、`validate.py`、`standards/evaluation_template.md` 与相关测试，并在 PR 中说明破坏性影响。
5. ⛔ 标记的结构是机器解析依赖，改名前请在 issue 中讨论。

## PR 流程

1. Fork → 分支 → 修改 → 本地 `pytest` 全绿 → 开 PR。
2. PR 描述写明：动机、改了什么、如何验证、是否破坏兼容。
3. 涉及评估口径/规则的改动， maintainers 会要求最小 3 次重复的回归一致性结果。

## 行为准则

见 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。贡献即表示你同意以尊重、建设性的方式参与。
