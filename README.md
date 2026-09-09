# multi-agent-shiniyaya

多 Agent 工程编排技能（Multi-agent engineering orchestration skill）。

本仓库是 **v2.0.0（Candidate34 final）**——经过 R32.43–R32.46 四轮对抗加固与独立终审的最终形态。

## 状态

| 门禁 | 结果 |
|---|---|
| 语义路由语料 | 453 条（dev 434 = 302 正 / 132 负；test 19）全绿 |
| 冻结 held-out | 14/14，SHA `285AF0A983A830D098C2C5727775445A826E82C92A7C6C0027C1264BC29C870E` |
| 单元测试 | 33/33（每个安装根） |
| 探针重放 | 23 个历史探针脚本 × 双根 990/990 零失败 |
| 官方 skill-creator 校验 | 通过 |
| 独立终审 | P0/P1/P2 = 0/0/0 PASS |
| 已知缺陷 | 0（两条设计决策负例：无基数裸 `agents`、单数 `agent`） |

## 结构（15 个受管文件）

```text
SKILL.md                    # 薄入口：intake + 不可协商规则 + 工作流
agents/openai.yaml          # Agent 元数据
references/                 # 执行路线、架构优先变更控制、Agent 提示模板、
                            # 批量公式、验证协议、Skill 升级协议、计划模板、
                            # DOCX 模板、路由语料 453、冻结 held-out、results.tsv
scripts/                    # validate_skill_contract.py（路由分类器+包验证器）
                            # test_validate_skill_contract.py（33 项单测）
```

> 注：`README.md` 是仓库级说明，不属于 skill 安装包；安装时只复制上表 15 个文件。

## 安装

复制 15 个受管文件到技能目录（保留结构）：

```powershell
# 例如安装到 .agents/skills/（双根安装保持字节一致）
Copy-Item -Recurse -Force SKILL.md, agents, references, scripts <你的技能目录>/multi-agent-shiniyaya/
```

## 验证

```powershell
$env:PYTHONUTF8 = '1'
python -B scripts/validate_skill_contract.py <安装目录> --peer <另一个安装目录>
python -B -m unittest test_validate_skill_contract   # cwd = scripts/
```

## 路由能力

`classify_prompt()` 识别中英双语的多 Agent 编排意图，四条路线：
`parallel-execution` / `read-only-audit` / `skill-program` / `artifact-management`，
并拒绝普通继续/状态询问、单文件工作、概念性/引用/假设/否定请求。

覆盖：基数词与量词几十种形态（含复合数、分数/分部范围、中文 两打/十来/百余/号/位）、
分配动词与情态（get/arrange/spin up/utilize/would-you-mind/go-ahead、进行时与 e-脱落动名词、
分配副词 each/both/separately）、审计同义词（comb/pore/go through、排查/体检/巡查/梳理/通读）、
全局与受限禁写（中英倒装）、`.jsx/.sol/.zig` 等 20+ 扩展名、Skill 连接词（含 not only…but also）、
全角冒号子句切分、bare-team 主语句等。

## 历史

- `v1.0.1`（2026-07-09）：基线，自指审计 64.8。
- `v1.0.2`（2026-07-09）：7 Agent 自指审计修复，scripts 完整实现。
- `v2.0.0`（2026-09-09）：R32.43 重构为薄入口+分层引用；R32.43–46 五+二轮控制器盲测对抗
  （142+25 探针、90+ 修复类别）、双根同步合同、验证器与 33 项单测、探针全绿、独立终审签收。
  证据链：宿主工程 `harness-w1-g1` 的 `.tmp/r32.43→r32.46 final manifests`（SHA 链连续）。

## 边界声明

静态路由合同口径：`modelInvocationTested=false`；`implementationReady/productionReady/releaseAuthorized=false`；
`actualLoaded=unknown`。本仓库发布的是技能文件与静态验证器，不包含任何凭据。
