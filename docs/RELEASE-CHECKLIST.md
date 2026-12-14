# 发布前检查清单

## A. 脱敏与合规（最高优先级）

- [ ] 全仓搜索无内网域名 / 内网 IP / 企业专名——用下方命令核查（敏感词表由维护者本地提供，勿写入仓库）。
- [ ] 无真实企业名、客户名单、产品名称清单。
- [ ] 无真实候选人姓名、联系方式、简历原件；`tests/data/` 仅合成样本。
- [ ] 无飞书 App ID / Secret / Wiki 空间 ID / 多维表格 token / 任何 API Key。
- [ ] 无 Codeup / Jenkins / K8s 集群信息、凭据名、webhook 地址。
- [ ] `.env`、`.local.*`、`secrets/`、`*.secret.*` 均未入库，且在 `.gitignore` 中。
- [ ] 评估维度不含受保护特征（年龄/性别/籍贯/婚育等）作为扣分项。
- [ ] README 与各文档含"仅辅助初筛、不作淘汰依据、须人工复核"免责声明。

## B. 功能验证

- [ ] `python -m pytest -q` 全部通过。
- [ ] `python examples/quickstart.py` 离线跑通，断言通过。
- [ ] 接真实 LLM 的示例里 Key 来自环境变量，未硬编码。
- [ ] `evaluate()` 对畸形输出会重试，重试耗尽抛 `EvaluationError`。
- [ ] 门槛"不满足"强制"不匹配"；CSR 命中时结论被封顶。

## C. 文档与元数据

- [ ] README：定位、使用场景、快速开始、与同类项目边界齐全。
- [ ] LICENSE = MIT；CONTRIBUTING / CODE_OF_CONDUCT / CHANGELOG 齐全。
- [ ] `pyproject.toml` 版本号与 CHANGELOG 一致。
- [ ] 所有 badge 链接、相对链接有效。
- [ ] `.gitignore` 覆盖 Python/测试/密钥/真实数据。

## D. 仓库卫生

- [ ] `git status` 干净，无 `__pycache__` / `.pytest_cache` / `.venv` 被跟踪。
- [ ] 无 >10MB 的大文件、无二进制资产（图片/压缩包）。
- [ ] 提交历史无敏感信息（如曾误提交需 rewrite，不能只删最新提交）。
- [ ] 默认分支保护、issue 模板、PR 模板就位（可选）。

## E. 一键脱敏自检命令

```bash
cd screen-consistency
# 通用模式扫描（与具体企业无关，命中即需人工确认）
grep -rInE 'cli_[a-z0-9]{8,}|10\.[0-9]+\.[0-9]+\.[0-9]+|sk-[A-Za-z0-9]{10,}|https?://[a-z0-9.-]+\.(internal|corp|local)|App Secret|tenant_access_token' \
  --exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=.pytest_cache . || echo "CLEAN"
# 企业专名/客户名单/IP 段：把词表放在仓库外的本地文件，运行时读取，绝不入库
grep -rInFf /path/to/local/private-terms.txt . \
  --exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=.pytest_cache || echo "CLEAN"
# 真实简历/二进制资产
find . -type f \( -name '*.pdf' -o -name '*.docx' -o -name '*.zip' -o -name '*.jpg' -o -name '*.png' \) -print
```

## F. 需要补充/整理的信息（发布前由维护者决定）

| 项 | 现状 | 建议 |
|---|---|---|
| 版本号/Release Tag | 0.1.0 | 首个可用版本打 `v0.1.0` tag |
| 仓库 URL | 已填 `github.com/yangkai3405-hue/screen-consistency` | 迁移仓库时需同步更新 README |
| Copyright 主体 | 已填 `yangkai3405-hue` | 变更维护主体时同步更新 LICENSE |
| 真实 LLM 适配示例 | 仅 OpenAI 兼容通用示例 | 如面向特定供应商，补一个可选 example（不含 Key） |
| 多语言 README | 仅中文 | 如需国际采用，补英文版 |
