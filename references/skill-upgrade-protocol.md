# multi-agent-shiniyaya Skill 升级/同步协议

> 版本：v1.0.0
> 创建：2026-07-09
> 所属 Skill：multi-agent-shiniyaya
> 设计依据：darwin-skill（9维评分药方 + 爬山优化）+ self-improving-agent（4阶段学习循环 + 晋升策略）+ skill-creator（验证 + 编辑工作流）

---

## 1. 触发机制

### 1.1 自动触发（每次多 Agent 会话后）

每次 multi-agent-shiniyaya Skill 完整执行（Phase 1 到 Phase 8 任一完整路径）后，自动启动本升级协议：

```
触发条件（满足任一即触发）：
  - Phase 6（验证）第3轮通过 → 自动启动升级评估
  - Phase 7（DOCX报告）生成完成 → 自动启动升级评估
  - Phase 8（代码应用与清理）完成 → 自动启动升级评估

自动触发的执行级别：
  - 快速评估模式（fast_eval）：只跑维度1-7（静态分析），维度8-9标记 dry_run
  - 完整评估模式（full_eval）：维度1-9全跑，包括实测表现
  - 默认：快速评估 → 若总分低于上次 ≥5 分，自动升级为完整评估
```

### 1.2 手动触发（用户主动指令）

当用户消息（中文或英文）包含以下任一短语时，手动触发本升级协议：

**核心触发词（最高优先级匹配）：**
- "skill升级"、"升级multi-agent"、"优化multi-agent"
- "检查skill质量"、"skill质量检查"、"skill评分"
- "multi-agent评分"、"multi-agent打分"
- "sync skill"、"sync multi-agent"、"skill sync"

**扩展触发词（上下文组合匹配）：**
- "检查" + "触发词" → 触发词精准度审查
- "验证" + "skill" + "同步" → 存储同步校验
- "回滚" + "skill" → 回滚协议激活
- "对比" + "skill" + "版本" → 旧版 vs 新版比较
- "检查" + "记忆" + "完整性" → 记忆文件完整性校验（作为升级协议的子检查项）

**防误触发规则：**
- 以下情况不触发本协议，交给其他 Skill 处理：
  - 用户明确指定其他 Skill 名（如"优化 darwin-skill"）→ 交给 darwin-skill
  - 用户只在讨论概念而非真的要升级（如"什么是 skill 升级"）→ 先解释，不执行
  - 用户输入的触发词在代码注释或引用块内 → 不触发

### 1.3 触发后的第一步

无论自动还是手动触发，第一步永远相同：

```
1. 读取 C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md（桌面版，备份源）
2. 读取 ~/.agents/skills/multi-agent-shiniyaya/SKILL.md（Claude Code 版，主用）
3. SHA256 比对两个文件，不一致则警告用户选择以哪个为准
4. 读取上一次 results.tsv（如存在）了解历史评分
5. 展示「本次升级计划摘要」给用户确认
```

### 1.4 升级门控（CHECKPOINT）

```
🔴 CHECKPOINT · 🛑 STOP：升级计划摘要展示后，等用户确认才执行。
```

摘要内容：
- 当前版本号（来自 SKILL.md frontmatter `metadata.version`）
- 上次评分（来自 results.tsv 最后一行，如有）
- 本次触发原因（自动/手动 + 具体触发词）
- 评估模式（快速/完整）
- 预计改动的维度范围

---

## 2. 九维度评估药方（适配 multi-agent-dev 上下文）

> 设计依据：darwin-skill 的 9 维评分体系（源自 SkillLens arXiv 2605.23899），针对 multi-agent 编排场景重新校准权重和评分标准。

### 2.1 结构维度（59 分）— 静态分析，逐条打分 1-10

| # | 维度 | 权重 | 评分标准（multi-agent-dev 适配版） |
|---|------|------|--------------------------------------|
| 1 | **Frontmatter 质量** | 7 | name 符合 hyphen-case 规范；description 包含「做什么 + 何时用 + 触发词」，长度 ≤1024 字符；`metadata.version` 字段存在且语义化版本号格式正确；`metadata.auto_update` 配置完整（enabled/mechanism/memory_sync/changelog）；**禁止 description 结尾加"灵活应用/根据情况判断"等空话尾巴** |
| 2 | **工作流清晰度** | 12 | Phase 0-8 步骤明确可执行，有序号，每步有明确输入/输出；触发词 A-G 类分类清晰不交叉；Agent Prompt 5 节模板完整描述；**Phase 间转换条件明确**（如"Phase 2 完成 → 🔴 CHECKPOINT 用户确认 → Phase 3"） |
| 3 | **失败模式编码** | 12 | **必须显式编码失败模式**：写出 Agent 超时→替换 Agent；语法验证失败→不进入下一批；文件冲突→隔离文件；记忆不一致→重写；Plan-Code Gap→标记 Requires Manual。**只写正向流程不写失败分支扣 ≥3 分** |
| 4 | **检查点设计** | 6 | Phase 1（GROUPS.md）和 Phase 2（FLEET.md）完成后有显性用户确认门控；**检查点必须显性标记（🔴/STOP/CHECKPOINT）**。v1.0.1中Phase 1/2正文已添加🔴 CHECKPOINT视觉标记。 |
| 5 | **可执行具体性** | 17 | 不模糊：batch_size 给出具体公式（max(1, min(16, cpu_cores - 2))），超时给出具体数值（10分钟），语法验证给出具体命令（`python -m py_compile *.py`），文件路径给出绝对路径。**禁止"建议/可以考虑/根据情况/灵活把握/视情况而定"等软化措辞**——出现 ≥3 处扣 ≥3 分 |
| 6 | **资源整合度** | 4 | references/ 下 9 个文件路径正确且内容可达；scripts/ 下 3 个脚本存在且可运行；memory/ 下 1 个文件存在（其余为运行时产物）；所有引用路径使用绝对路径或相对于 Skill 根目录的路径 |

### 2.2 效果维度（35 分）— 需要实测

| # | 维度 | 权重 | 评分标准（multi-agent-dev 适配版） |
|---|------|------|--------------------------------------|
| 7 | **整体架构** | 12 | Phase 0-8 结构层次清晰、不冗余不遗漏；Hard Rules（16条）和 Anti-patterns（9条）不重叠不矛盾；Phase 0-8 的依赖关系明确；**冗余/AI 腔废话段落出现一处扣 1 分**："说白了/换句话说/首先其次综上/总而言之/值得注意的是/由此可见/不难发现"等禁用词 |
| 8 | **实测表现** | 23 | 用 2-3 个真实多 Agent 场景测试 prompt 跑一遍，验证输出质量是否符合 Skill 宣称的能力。测试 prompt 设计见 2.4 节 |

### 2.3 Meta-skill 维度（6 分）— 反例与黑名单

| # | 维度 | 权重 | 评分标准（multi-agent-dev 适配版） |
|---|------|------|--------------------------------------|
| 9 | **反例与黑名单** | 6 | Skill **必须有"不要做什么"的反例清单**；当前 SKILL.md 已有 Anti-patterns 章节（Plan-Code Gap / Shared File Contention / Batch Bloat / One-pass Memory / Context-starvation / Vague Prompts / Silent Failure / Single-layer Myopia），共 8 条。评分标准：≥5 条具体反例且有「为什么」+「替代做法」= 满分（10）；3-4 条 = 6-7 分；<3 条 = 扣 ≥3 分。当前 8 条已有「反例名称 + 简短描述」，但缺少 darwin-skill 式的三段式表格（反模式 / 为什么不要做 / 替代做法），这是可改进点 |

### 2.4 维度 8（实测表现）详细执行方法

为 multi-agent-shiniyaya 设计 2-3 个典型测试 prompt：

**测试 Prompt 1（Happy Path — 最典型场景）：**
```
用户："对 c:\Users\shiniyaya\Desktop\cc 项目进行深度开发，使用多 agent 对所有 skill 同时开发，汇总后写入桌面并写入记忆"
→ 预期：Skill 自动加载，执行 Phase 1→2→3→4→5→6→7→8 完整流程
→ 评分角度：
  - 是否正确识别触发词并加载 Skill？
  - Phase 1 GROUPS.md 是否正确生成（8层分类 + 文件归类）？
  - Phase 2 FLEET.md 是否正确生成（Agent-Skill-文件映射）？
  - Phase 4 并发启动是否按 batch_size 分批？
  - Phase 5 结果聚合是否做了去重？
  - Phase 6 验证是否执行了 3 轮？
  - Phase 7 DOCX 报告是否生成到桌面？
```

**测试 Prompt 2（部分流程 — 只做审计）：**
```
用户："用表格一一标注出所有 skill 的使用情况，读取先前的开发记忆，并且汇报给我使用情况"
→ 预期：Skill 加载，识别为 B 类触发（代码审计），可能只执行 Phase 1+2+5（不执行完整开发）
→ 评分角度：
  - 是否正确识别为审计场景而非完整开发？
  - 是否读取了 MEMORY.md 中的历史记忆？
  - 表格输出是否标注了所有 Skill 的使用情况？
```

**测试 Prompt 3（产物应用 — 要求对比和回滚）：**
```
用户："把 skill 开发出来的产物可利用的部分使用进我们的软件中，对优化前的代码和优化后的进行对比，如果出现优化后的功能无法使用的情况考虑回退到优化前重新优化"
→ 预期：Skill 加载，识别为 C 类触发（产物应用），执行 Phase 8 + 回滚相关逻辑
→ 评分角度：
  - 是否正确处理了 Applied/Partially Applied/Requires Manual 三种状态？
  - 对比逻辑是否清晰（git diff 展示）？
  - 回滚路径是否正确（git revert 而非 reset --hard）？
```

**实测执行方式：**
1. spawn 独立子 Agent（不共享当前会话上下文）执行测试 prompt
2. 对比带 Skill 跑 vs 不带 Skill 跑的 baseline
3. 若子 Agent 不可用（超时/资源限制），退化为「干跑验证」：读完 Skill 后模拟执行思路，判断流程是否合理
4. 干跑比例 > 30% → 维度 8 评估失效警告（在 results.tsv 的 note 列标注 `⚠️ dry_run_ratio_high`）

### 2.5 评分计算公式

```
维度得分[i] = 评分(1-10分) × 权重[i]
原始总分 = Σ(维度得分[1..9])
最终总分 = 原始总分 / 10  （满分 100，保留 1 位小数）

改进判定：新总分 > 旧总分（严格大于，不靠四舍五入）
```

### 2.6 与 darwin-skill Rubric 的差异说明

本药方直接复用了 darwin-skill 的 9 维结构和权重分配（总权重 100），以下是与 darwin-skill 的差异点：

| 差异点 | darwin-skill 原版 | multi-agent 适配版 | 原因 |
|--------|------------------|-------------------|------|
| 维度 2 评分标准 | 通用 workflow 清晰度 | Phase 0-8 + 触发词 A-G 类分类是否清晰 | multi-agent 的工作流以 Phase 0-8 为核心 |
| 维度 3 失败模式 | 通用 if-then fallback | Agent 超时/语法失败/文件冲突/记忆不一致 等具体场景 | multi-agent 有特定的失败模式集合 |
| 维度 4 检查点 | 关键决策前用户确认 | Phase 1/2 用户确认门控 + 显性视觉标记 | multi-agent 的 Phase 1+2 是用户确认的关键节点 |
| 维度 5 可执行性 | 通用参数/格式/示例 | batch_size 公式/超时时间/验证命令 等具体数值 | multi-agent 有特定的可量化参数 |
| 维度 6 资源整合 | 通用 references/scripts/assets | references/ + scripts/ + memory/ 三层资源 | multi-agent 有额外的 memory/ 资源层 |
| 维度 8 测试 prompt | 通用场景设计 | 3 个分层测试 prompt（Happy Path / 审计 / 产物应用） | 覆盖 multi-agent 的 A/B/C 三类触发 |
| 维度 9 反例 | 通用反例清单 | 8 条 Anti-patterns，要求三段式表格（反模式/为什么/替代） | multi-agent 已有 8 条反例，但格式可强化 |
| Runtime 适配性审查 | 独立 gate 项 | 不设独立 gate 项（multi-agent 是 Claude Code 专用 Skill，不属于多 Runtime Skill） | multi-agent 明确绑定 Claude Code（batch_size 依赖 Claude Code Agent 机制） |

---

## 3. 爬山优化循环（Hill-Climbing，最多 3 轮）

> 设计依据：darwin-skill Phase 2 优化循环，包含维度相关簇警告（HL-3）、触顶自动 break（HL-4）、探索性重写（Phase 2.5）。

### 3.1 优化流程

```
输入：当前 SKILL.md 的 9 维评分（来自 Phase 1 基线评估）
前提：用户已确认进入优化阶段

for round in 1..3:
    round += 1

    # Step 1: 诊断
    找出得分最低的维度（维度分 = 评分 × 权重 / 10，即加权贡献最低的维度）
    # ⚠️ 警告：dim2（工作流清晰度）/ dim3（失败模式编码）/ dim4（检查点设计）是相关簇
    # 修其中一个时，另两个常跟着涨分。不要因为 dim3 最低就单独修，
    # 要先看整簇短板再决定是否同步改。
    # 具体操作：
    #   1. 如果 dim3 最低且 dim2/dim4 也低于 7 分 → 本轮同步改进 dim2+dim3+dim4
    #   2. 如果 dim3 最低但 dim2/dim4 均 ≥ 8 分 → 本轮只修 dim3
    #   3. 如果最低维度不是 dim2/3/4 之一 → 正常单维度改进

    # Step 2: 提出改进方案
    针对最低维度（或相关簇），生成 1 个具体改进方案：
      - 改什么（具体段落/行/章节）
      - 为什么改（对应评分标准的哪条）
      - 预期提升多少分（具体数值）
    # ⚠️ 改动前对照反例黑名单（第 2.3 节维度 9），任一反模式命中 → 改方案

    # Step 3: 执行改进
    编辑 SKILL.md（桌面版 + Claude Code 版同步编辑，见第 4 节存储同步协议）
    git add + git commit（message 格式："optimize(multi-agent): round {N} - {改进维度} - {改进摘要}"）

    # Step 4: 重新评估
    - 结构维度（1-7, 9）：主 agent 重新打分
    - 效果维度（8）：spawn 独立子 agent 重跑测试 prompt（关键！不能自己改自己评）

    # Step 5: 决策
    if 新总分 > 旧总分:
        本轮状态 = "keep"，更新旧总分为新总分
        # HL-4 见好就收：连续 2 轮 Δ < 2.0 分 → break 进汇总阶段
        if 本轮 Δ < 2.0 AND 上一轮 Δ < 2.0:
            print("触顶信号：连续 2 轮边际收益 < 2 分，停止优化避免过度调整")
            break
    else:
        本轮状态 = "revert"
        git revert HEAD（创建新 commit 回滚，不用 reset --hard）
        记录失败尝试到 results.tsv
        break  # 该维度到瓶颈，本轮优化结束

    # Step 6: 日志
    追加一行到 results.tsv（格式见 3.3 节）

# 优化循环结束
```

### 3.2 探索性重写（按需触发）

当爬山优化连续 2 个维度都在 round 1 就 break（涨不动）时，提议一次探索性重写：

```
触发条件：连续 2 个维度的第 1 轮都 revert（总分不涨）

执行流程：
1. 选一个瓶颈最严重的维度
2. git stash 保存当前最优版本
3. 从头重写该维度的相关章节（不是微调，是重新组织结构和表达方式）
4. 重新评估
5. if 重写版 > stash 版: 采用重写版
   else: git stash pop 恢复

🔴 CHECKPOINT · 🛑 STOP：必须征得用户同意后才执行探索性重写！
```

### 3.3 results.tsv 格式

文件位置：`C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\results.tsv`

```tsv
timestamp	commit	skill	old_score	new_score	status	dimension	note	eval_mode	version
2026-07-09T10:00	baseline	multi-agent-shiniyaya	-	72.5	baseline	-	初始基线评估	full_test	v1.0.0
2026-07-09T10:15	a1b2c3d	multi-agent-shiniyaya	72.5	76.8	keep	dim3:失败模式编码	补充Agent超时fallback表	full_test	v1.0.1
2026-07-09T10:30	b2c3d4e	multi-agent-shiniyaya	76.8	76.2	revert	dim7:整体架构	过度细化架构描述	dry_run	v1.0.1
```

列定义（10 列，比 darwin-skill 的 9 列多一列 `version`）：

| 列名 | 类型 | 说明 |
|------|------|------|
| timestamp | ISO 8601 | 评估/优化时间 |
| commit | string | git commit SHA（baseline 表示基线评估，无 commit） |
| skill | string | 固定值 `multi-agent-shiniyaya` |
| old_score | float | 改进前总分（baseline 行填 `-`） |
| new_score | float | 改进后总分 |
| status | enum | `baseline` / `keep` / `revert` / `error` |
| dimension | string | 本轮改动的维度编号+名称 |
| note | string | 详细备注（失败原因/反模式命中/触顶信号/干跑警告） |
| eval_mode | enum | `full_test`（跑了子 Agent 测试）/ `dry_run`（模拟推演） |
| version | string | 对应的 SKILL.md frontmatter `metadata.version` |

### 3.4 异常处理（爬山优化中）

以下异常按预定义规则处理，绝不静默跳过：

| 场景 | 触发条件 | 处理动作 |
|------|---------|---------|
| 不在 git 仓库 | `git rev-parse` 在桌面文件夹失败 | 询问用户：执行 `git init` 初始化仓库 或 回退到文件备份（`cp SKILL.md SKILL.md.bak.YYYYMMDD-HHMM`） |
| results.tsv 缺失 | `references/results.tsv` 不存在 | 新建并写表头行（10 列含 version） |
| results.tsv 损坏 | 列数不匹配 / 非 TSV 格式 | 备份为 `results.tsv.bak.YYYYMMDD-HHMM` 后重建，告知用户 |
| `git revert` 失败 | 冲突 / 工作树脏 | 先 `git stash`，重试；仍失败则从上个 commit 的 SKILL.md 读出覆盖当前文件手动恢复 |
| MAX_ROUNDS 触顶（3 轮） | 已跑 3 轮仍有短板 | 不强制 break，展示当前最弱维度问用户「继续加 1 轮 / 进入探索性重写 / 收工」 |
| 优化后超 150% 体积 | 新文件 > 原 × 1.5 | 拒绝提交，回到改进步骤精简（删冗余/合并重复），再评 |
| 分数计算漂移 | 浮点精度 | 总分保留 1 位小数，改进需严格 > 旧分（不靠四舍五入） |
| 子 Agent 不可用 | 维度 8 实测时超时/资源限制 | 降级为干跑验证，results.tsv 标注 `dry_run`；连续 3 次 dry_run → 弹出警告建议用户手动验证 |

### 3.5 反例黑名单（dim9 应用：升级协议自己优化时的禁令）

本表在每轮 Step 2（提出改进方案）前必须对照一次。任一反模式命中 → 改方案。

| # | 反模式 | 为什么不要做 | 替代做法 |
|---|--------|-------------|---------|
| 1 | **同 context 自评自改** | 改完后立刻在同一 Claude session 打分，有「我刚改的肯定更好」乐观偏差（SkillLens 实证 LLM-as-judge 准确率仅 46.4%） | 必须 spawn **独立子 Agent** 评分，维度 8 至少 1 个独立 judge |
| 2 | **`git reset --hard` 当回滚** | 会丢工作树未提交改动；CI 历史断裂 | 用 `git revert HEAD` 创建反向 commit，保留可追溯链 |
| 3 | **为凑分增冗余** | 触顶后继续硬改往往是「加废话/加段落让 LLM 觉得更详细」，实际质量不变 | 触顶信号（连续 2 轮 Δ<2 分）→ break 进第 5 节验证汇总，**见好就收** |
| 4 | **跳过测试 prompt 直接评分** | 没有测试 prompt 的维度 8 是凭空打分，权重 23% 等于编造 | 必须设计 2-3 个测试 prompt；若用户不提供，默认编 3 个并展示确认 |
| 5 | **轮内改多个维度（相关簇除外）** | 多变量同时变，分数升降无法归因到具体改动 | 每轮 1 个维度（或 1 个相关簇 dim2/3/4）；其他维度下一轮 |
| 6 | **dry_run 比例 > 30%** | 维度 8 实测维度形同虚设，分数虚高（darwin-skill 早期 40 次记录 67% dry_run，0 revert） | 强制至少 1 个真实 full_test；dry_run 多的优化在 results.tsv 显式打 ⚠️ |
| 7 | **静默跳过异常** | 遇到 git/tsv 异常时静默继续，破坏 ratchet 完整性 | 异常表（第 3.4 节）9 条 fallback 必须先告知用户再处理 |
| 8 | **只改桌面版不同步 Claude Code 版** | 两个位置内容不一致，Claude Code 实际加载的是旧版 | 每轮改动必须同时写入桌面版和 Claude Code 版，并用 SHA256 验证一致性 |
| 9 | **升级协议本身修改 Skill 的核心功能** | 升级协议只优化"怎么写"和"怎么执行"，不改"做什么"（约束规则第一条） | 改变 Phase 0-8 流程结构/新增 Phase/移除 Hard Rules 等核心功能修改 → 必须先征得用户同意 |

---

## 4. 存储同步协议

### 4.1 四个存储位置

multi-agent-shiniyaya Skill 的 SKILL.md 必须在以下 4 个位置保持同步。任何一处变更必须同步到其余 3 处。

| 编号 | 路径 | 角色 | 读写属性 |
|------|------|------|---------|
| **位置 1** | `~/.agents/skills/multi-agent-shiniyaya/SKILL.md` | **主用**（Claude Code 实际读取并执行此文件） | 可写（升级时覆盖） |
| **位置 2** | `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md` | **备份 + GitHub 源**（桌面文件夹是完整的 Skill 包，包含 references/ scripts/ memory/ 子目录） | 可写（升级时覆盖） |
| **位置 3** | `~/.claude/projects/c--/memory/multi-agent-shiniyaya-skill-reference.md` | **记忆参考**（记录 Skill 创建的背景、方法论来源、触发词库摘要、实施状态） | 可写（升级后更新版本号+状态） |
| **位置 4** | `~/.claude/projects/c--/memory/MEMORY.md` | **记忆索引**（MEMORY.md 中的索引条目，指向位置 3 的参考文档） | 可写（版本号变更时更新索引行） |

### 4.2 同步流程（每次升级后强制执行）

```
Step 1: 编辑 SKILL.md（以位置 2 桌面版为编辑起点）
  → 编辑 C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md

Step 2: 复制到位置 1（Claude Code 主用位置）
  → cp "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md" \
       "$HOME/.agents/skills/multi-agent-shiniyaya/SKILL.md"

Step 3: 验证位置 1 与位置 2 的一致性
  → sha256_loc1=$(sha256sum "$HOME/.agents/skills/multi-agent-shiniyaya/SKILL.md" | cut -d' ' -f1)
  → sha256_loc2=$(sha256sum "C:/Users/shiniyaya/Desktop/multi-agent-shiniyaya/SKILL.md" | cut -d' ' -f1)
  → if [ "$sha256_loc1" != "$sha256_loc2" ]; then
       echo "❌ SHA256 MISMATCH! 位置1($sha256_loc1) != 位置2($sha256_loc2)"
       exit 1
    fi
  → ✅ SHA256 一致 → 继续

Step 4: 更新位置 3（记忆参考文件）
  → 更新 ~/.claude/projects/c--/memory/multi-agent-shiniyaya-skill-reference.md 中的：
    - 版本号（与 SKILL.md frontmatter metadata.version 一致）
    - 实施状态中的完成项（打勾）
    - 底部"最后更新"时间戳

Step 5: 更新位置 4（MEMORY.md 索引）
  → 若 SKILL.md 版本号变化，更新 MEMORY.md 中 multi-agent 索引行的版本描述
  → 索引行格式保持不变（链接式：`[multi-agent-shiniyaya Skill 参考文档](multi-agent-shiniyaya-skill-reference.md) — ...`）
  → 无需修改索引行内容，除非 Skill 的核心能力描述发生了变化
```

### 4.3 首次部署时的完整同步

如果位置 1（Claude Code 主用位置）不存在，执行首次完整部署：

```bash
# 1. 创建目标目录
mkdir -p "$HOME/.agents/skills/multi-agent-shiniyaya"

# 2. 复制完整 Skill 包（不只是 SKILL.md，还包括 references/ scripts/ memory/ 子目录）
cp -r "C:/Users/shiniyaya/Desktop/multi-agent-shiniyaya/"* \
      "$HOME/.agents/skills/multi-agent-shiniyaya/"

# 3. 验证
diff "C:/Users/shiniyaya/Desktop/multi-agent-shiniyaya/SKILL.md" \
     "$HOME/.agents/skills/multi-agent-shiniyaya/SKILL.md"
# 输出为空 → ✅ 一致

# 4. 更新记忆参考文件（位置 3）
# 将 multi-agent-shiniyaya-skill-reference.md 中的实施状态 [ ] 项更新为 [x]

# 5. 确认 MEMORY.md 索引条目存在（位置 4）
grep "multi-agent-shiniyaya" "$HOME/.claude/projects/c--/memory/MEMORY.md"
# 应有输出 → ✅ 索引条目存在
```

### 4.4 跨位置不一致时的解决策略

| 不一致情况 | 检测方式 | 解决策略 |
|-----------|---------|---------|
| 位置 1 最新，位置 2 较旧 | SHA256 不同 + 位置 1 的修改时间更新 | 以位置 1 为准，复制到位置 2，然后更新位置 3/4。**询问用户确认**（可能位置 1 是手动修改的） |
| 位置 2 最新，位置 1 较旧 | SHA256 不同 + 位置 2 的修改时间更新 | 以位置 2 为准（这是正常情况，桌面版是编辑起点），复制到位置 1 |
| 位置 1 或 2 缺失 | 文件不存在 | 从存在的一方复制到缺失方。若两方都缺失 → 严重错误，终止，请求用户提供备份 |
| 位置 3（记忆参考）的版本号与 SKILL.md 不一致 | 手动对比 version 字段 | 更新位置 3 的版本号为 SKILL.md frontmatter 中的 version |
| 位置 4（MEMORY.md）缺少 multi-agent 索引 | grep 无结果 | 追加索引条目（格式参照现有 MEMORY.md 的列表格式） |

### 4.5 同步文件完整性清单

除了 SKILL.md 本身，以下附属文件也需要在位置 1 和位置 2 之间保持一致：

| 文件 | 同步必要性 | 说明 |
|------|-----------|------|
| `SKILL.md` | **必须** | 核心工作流文件 |
| `CHANGELOG.md` | **必须** | 版本更新日志（升级后追加新条目） |
| `README.md` | **推荐** | 使用说明（版本号需与 SKILL.md 一致） |
| `references/*.md` | **推荐** | 9 个参考文档（内容变更时同步） |
| `scripts/*.py` | **推荐** | 3 个脚本（代码变更时同步） |
| `memory/*.md` | **不需要** | 记忆文件是执行产物，每次执行不同，不需要跨位置同步 |
| `gen_docx.py` | **不需要** | 桌面版专属辅助脚本，Claude Code 版不需要 |
| `__pycache__/` | **不需要** | Python 缓存，不应同步 |
| `*.docx` | **不需要** | 生成产物，每次执行不同 |

---

## 5. 验证清单（升级后）

每次升级完成后，逐项检查以下清单。全部通过才算升级成功。

### 5.1 前置条件

- [ ] 用户已确认本轮改进（Phase 2 CHECKPOINT 通过）

### 5.2 YAML Frontmatter 校验

- [ ] 运行 `quick_validate.py` 通过：
  ```bash
  python "C:\Users\shiniyaya\.claude\skills\skill-creator\scripts\quick_validate.py" \
         "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya"
  ```
- [ ] `name` 字段 = `multi-agent-shiniyaya`（未变）
- [ ] `description` 字段存在，长度 ≤1024 字符，无尖括号（`<` `>`）
- [ ] `metadata.version` 字段存在，且是语义化版本号（`x.y.z` 格式）
- [ ] `metadata.auto_update.enabled` = `true`
- [ ] `metadata.auto_update.mechanism` 包含 `self-improving-agent`
- [ ] `metadata.auto_update.memory_sync` 至少包含位置 3 和位置 4 的路径
- [ ] `description` 末尾无空话尾巴（"灵活应用/根据情况判断/视情况而定"）

### 5.3 文件存在性校验

- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\CHANGELOG.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\README.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\` 目录存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\agent-prompt-template.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\group-taxonomy.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\batch-size-formula.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\docx-structure.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\verification-protocol.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\plan-code-gap-postmortem.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\skill-usage-verdict.md` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\scripts\aggregate.py` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\scripts\generate-report.py` 存在
- [ ] `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\scripts\progress-dashboard.py` 存在
- [ ] SKILL.md 中引用的所有文件路径均可通过 `ls <路径>` 访问到

### 5.4 触发词测试

- [ ] 测试核心触发词：输入 `"skill升级"` → Skill 自动加载并进入升级评估模式 → 通过
- [ ] 测试核心触发词：输入 `"优化multi-agent"` → Skill 自动加载并进入优化模式 → 通过
- [ ] 测试核心触发词：输入 `"检查skill质量"` → Skill 自动加载并进入评估模式 → 通过
- [ ] 测试防误触发：输入 `"我想了解一下什么是skill升级"` → 不触发升级协议，返回解释性回答 → 通过
- [ ] 测试防误触发：输入 `"优化 darwin-skill"` → 不触发本协议，交给 darwin-skill 处理 → 通过
- [ ] 测试 A 类触发词（深度开发）：输入 `"深度开发"` → Skill 加载，执行完整 Phase 0-8 → 通过
- [ ] 测试 B 类触发词（代码审计）：输入 `"对bug的扫描"` → Skill 加载，执行审计路径 → 通过
- [ ] 测试 C 类触发词（产物应用）：输入 `"把skill开发出来的产物可利用的部分使用进我们的软件中"` → Skill 加载，执行应用路径 → 通过

### 5.5 CHANGELOG 更新校验

- [ ] `CHANGELOG.md` 已追加新的版本条目
- [ ] 新条目标题格式：`## v{x}.{y}.{z} — <简短描述> (<日期>)`
- [ ] 新条目包含：本次改动维度 + 改动前后分数 + 改动摘要 + 来源（升级协议自动触发 / 用户手动触发）
- [ ] 新条目与 SKILL.md frontmatter `metadata.version` 中的版本号一致

### 5.6 版本号一致性校验

- [ ] `SKILL.md` frontmatter `metadata.version` = `v{x}.{y}.{z}`（语义化版本号）
- [ ] `README.md` 中的版本号 = 同样 `v{x}.{y}.{z}`
- [ ] `CHANGELOG.md` 中最新条目的版本号 = 同样 `v{x}.{y}.{z}`
- [ ] 位置 3（记忆参考）中的版本号 = 同样 `v{x}.{y}.{z}`

### 5.7 存储同步校验

- [ ] 位置 1（`~/.agents/skills/multi-agent-shiniyaya/SKILL.md`）存在
- [ ] 位置 2（`C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md`）存在
- [ ] SHA256（位置 1）= SHA256（位置 2）
- [ ] 位置 3（`~/.claude/projects/c--/memory/multi-agent-shiniyaya-skill-reference.md`）存在且版本号一致
- [ ] 位置 4（`~/.claude/projects/c--/memory/MEMORY.md`）包含 multi-agent 索引条目
- [ ] 位置 1 的 `CHANGELOG.md` = 位置 2 的 `CHANGELOG.md`（SHA256 一致）

### 5.8 Git 状态校验

- [ ] 桌面文件夹是 git 仓库（`git rev-parse --git-dir` 成功）
- [ ] 本轮改动已 commit（`git log -1 --oneline` 显示最新 commit 为本轮优化）
- [ ] 无未提交的改动（`git status --porcelain` 输出为空或只有 results.tsv 未跟踪）

---

## 6. 回滚协议

### 6.1 标准回滚（通过 git revert）

```
触发条件：优化后新总分 ≤ 旧总分（改进失败），或用户主动要求回滚

执行流程：
1. 确认当前 commit 是本轮优化的 commit
   git log -1 --oneline --format="%h %s"

2. 执行 git revert（创建反向 commit，保留可追溯链）
   git revert HEAD --no-edit
   # 失败处理：
   if git revert 失败:
       git stash                    # 暂存工作区改动
       git revert HEAD --no-edit    # 重试
       if 仍然失败:
           从上一个 commit 的 SKILL.md 读出内容覆盖当前文件
           git add SKILL.md
           git commit -m "revert(manual): restore SKILL.md from previous commit"
       git stash pop                # 恢复工作区（如有）

3. 同步回滚后的文件到位置 1
   cp "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md" \
      "$HOME/.agents/skills/multi-agent-shiniyaya/SKILL.md"

4. 验证 SHA256 一致
   sha256sum 位置1 SKILL.md == sha256sum 位置2 SKILL.md

5. 记录回滚到 results.tsv
   status = "revert"
   note = "回滚原因：{新总分} ≤ {旧总分}，具体原因：{简述}"

6. 更新位置 3 和 4（版本号回退到回滚前的版本）
```

### 6.2 禁止的回滚方式

| 禁止的命令 | 原因 | 正确替代 |
|-----------|------|---------|
| `git reset --hard HEAD~1` | 丢失工作树未提交改动，CI 历史断裂 | `git revert HEAD` |
| `git push --force` | 若已推送到远程，会破坏远程历史 | `git revert` + `git push` |
| 直接手动覆盖文件后 commit | 丢失改动追溯链 | `git revert` 自动生成反向 commit |
| 删除 SKILL.md 再重新复制旧版 | 丢失 git 历史中该文件的所有版本 | `git checkout <旧commit> -- SKILL.md` + commit |

### 6.3 非 Git 环境回退（备选方案）

如果桌面文件夹不是 git 仓库且无法初始化 git：

```
1. 确认备份文件存在
   查找最近的 .bak 文件：
   ls "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md.bak."*

2. 从备份恢复
   cp "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md.bak.YYYYMMDD-HHMM" \
      "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md"

3. 同步到位置 1
   cp "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md" \
      "$HOME/.agents/skills/multi-agent-shiniyaya/SKILL.md"

4. 记录到 results.tsv
   status = "revert"
   note = "非git回退：从备份文件 SKILL.md.bak.YYYYMMDD-HHMM 恢复"

5. 建议用户初始化 git 仓库以防止未来丢失历史
```

### 6.4 results.tsv 失败记录保留

无论回滚方式如何，失败的优化尝试**必须保留在 results.tsv 中**：

- 状态列 = `revert`
- note 列包含具体失败原因（如 `dim3修改后dim2下跌，总分-1.5`）
- 这些记录是后续优化的关键参考——避免重复踩坑
- results.tsv 从不删除行，只追加

---

## 7. 快速参考：升级协议执行速查

### 7.1 一句话总结

```
触发 → 基线评估(9维打分) → 爬山优化(1-3轮) → 存储同步(4位置) → 验证清单(全部打勾) → 回滚(仅当失败)
```

### 7.2 命令速查

| 操作 | 命令 |
|------|------|
| SHA256 校验 | `sha256sum ~/.agents/skills/multi-agent-shiniyaya/SKILL.md "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md"` |
| Frontmatter 验证 | `python "C:\Users\shiniyaya\.claude\skills\skill-creator\scripts\quick_validate.py" "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya"` |
| 同步到 Claude Code | `cp "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md" "$HOME/.agents/skills/multi-agent-shiniyaya/SKILL.md"` |
| 首次完整部署 | `cp -r "C:/Users/shiniyaya/Desktop/multi-agent-shiniyaya/"* "$HOME/.agents/skills/multi-agent-shiniyaya/"` |
| 查看历史评分 | `cat "C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\results.tsv"` |
| Git 回滚 | `git revert HEAD --no-edit` |
| 查看最近优化 | `git log --oneline -5` |

### 7.3 文件路径速查

| 文件 | 绝对路径 |
|------|---------|
| SKILL.md（桌面版，编辑起点） | `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\SKILL.md` |
| SKILL.md（Claude Code 版，主用） | `~/.agents/skills/multi-agent-shiniyaya/SKILL.md` |
| 记忆参考（位置 3） | `~/.claude/projects/c--/memory/multi-agent-shiniyaya-skill-reference.md` |
| MEMORY.md 索引（位置 4） | `~/.claude/projects/c--/memory/MEMORY.md` |
| CHANGELOG | `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\CHANGELOG.md` |
| results.tsv（升级日志） | `C:\Users\shiniyaya\Desktop\multi-agent-shiniyaya\references\results.tsv` |
| quick_validate.py | `C:\Users\shiniyaya\.claude\skills\skill-creator\scripts\quick_validate.py` |
| darwin-skill SKILL.md（评分药方参考） | `C:\Users\shiniyaya\.claude\skills\darwin-skill\SKILL.md` |
| self-improving-agent SKILL.md（学习循环参考） | `C:\Users\shiniyaya\.claude\skills\self-improving-agent\SKILL.md` |

---

## 8. 协议版本与自升级

### 8.1 本协议的版本

本协议文件（`skill-upgrade-protocol.md`）自身遵循语义化版本号：

- **当前版本**：v1.0.0（2026-07-09）
- **版本号位置**：本文件顶部 YAML frontmatter 区域（以 Markdown 注释形式，见文件开头）

### 8.2 本协议的升级

本协议也受升级循环管辖：

- 当本协议在执行中暴露出缺陷（如触发词遗漏、评分标准与实际不符、同步流程有步骤遗漏），自动记录到 results.tsv 的 note 列
- 累积 3 条针对本协议的改进建议后，自动触发一次对本协议的升级
- 本协议的升级同样遵循第 3 节的爬山优化循环 + 第 4 节的存储同步协议

### 8.3 协议与 Skill 的版本关联

| 协议版本 | 配套 SKILL.md 版本 | 说明 |
|---------|-------------------|------|
| v1.0.0 | v1.0.x | 初始协议，覆盖 9 维评估 + 爬山优化 + 4 位置同步 + 验证清单 + 回滚 |
| 未来 | 未来 | 协议升级后更新此表 |

---

## 设计灵感与学术依据

- **darwin-skill**（[github.com/alchaincyf/darwin-skill](https://github.com/alchaincyf/darwin-skill)）：9 维评分药方 + 爬山优化循环 + 反例黑名单，本协议的核心架构来源
- **self-improving-agent**：4 阶段学习循环（Extract→Abstract→Update→Consolidate）+ Promotion Policy，本协议的自动触发和记忆同步的来源
- **skill-creator**：quick_validate.py 验证脚本 + 编辑工作流（Read→Draft→Validate→Simplify），本协议验证清单的参考
- **SkillLens**（arXiv 2605.23899）：LLM-as-judge 实证（46.4%→73.8%），本协议评分独立性要求（独立子 Agent 评分）的理论依据
- **SkillOpt**（arXiv 2605.23904）：validation-gated edits 形式化框架，本协议的"改进→评估→保留/回滚"闭环的理论依据
- **autoresearch**（[github.com/karpathy/autoresearch](https://github.com/karpathy/autoresearch)）：单一可编辑资产 + git ratchet + 只保留改进，本协议爬山优化的设计哲学来源
