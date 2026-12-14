# screen-consistency

一个只保留核心逻辑的轻量评估框架：把“结论是否可辩护”从提示词里抽出来，交给确定性的 CSR、校验和兜底规则处理。

## 定位

- 只做**评估逻辑**，不携带任何业务标准、示例简历或知识库。
- 你可以把它接到自己的打分器、岗位标准或招聘流水线里。
- 输出结果必须经人工复核，不能直接作为淘汰依据。

## 快速开始

```bash
git clone https://github.com/yangkai3405-hue/screen-consistency.git
cd screen-consistency
python examples/quickstart.py
```

接入自己的岗位标准时，把 `standard_text` 换成你的标准文本，把 `resume_text` 换成已脱敏的候选人资料即可。

## 运行测试

```bash
python -m pytest -q
```

## 目录

```
src/screen_consistency/
├── schema.py        # 输出结构定义
├── validate.py      # 结果校验
├── consistency.py   # 结论兜底与一票否决
├── csr.py           # 一致性审查规则
├── prompt.py        # 提示词构造
├── llm.py           # Mock / OpenAI 兼容后端
└── engine.py        # evaluate / route 编排
```

## 许可

MIT。
