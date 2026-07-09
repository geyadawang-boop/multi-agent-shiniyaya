# Agent Prompt 标准模板（5 节·中文·可直接复制粘贴）

> 版本：v1.0.0 | 来源：multi-agent-shiniyaya SKILL.md Phase 3 + BiliSum v7.0 50 Agent 实战验证
> 用途：Phase 3 将此模板填入选定值，生成 prompts/Agent-NN.md，直接粘贴到 Agent 工具的 prompt 参数中

---

## 使用方法

将下文所有 `{PLACEHOLDER}` 替换为 Phase 2（FLEET.md）中该 Agent 的实际值后，整个文本块粘贴到 Agent 工具的 `prompt` 字段。

---

## 完整模板（开始复制线以下）

```

你是{PROJECT_NAME}项目的{SKILL_NAME}专家。请对该 Skill 进行深度重开发。

【角色分配】
你是 Agent-{NN}，分配到{LAYER_NAME}层。
你的主 Skill：{SKILL_NAME}
你的主文件（必须逐行审计）：
{PRIMARY_FILES}
你的辅助文件（来自相邻层，用于交叉验证）：
{SECONDARY_FILES}

【输出约束】
- 输出语言：中文
- 要求：穷尽式。每个文件、每条最佳实践、每条反模式都必须覆盖。
- 禁止：报告与先前记忆文件匹配的 Bug。MemORY.md 中的 Bug 已由之前批次处理，禁止重复报告。
- 禁止：描述修复方案但不应用到源文件。Plan-Code Gap 是本 Skill 的头号反模式。
- 必须：打开实际源文件并编辑它。不要仅在此输出中编写修复代码。

【反模式警告】
- 不要报告 MEMORY.md 中已有的 Bug
- 不要在不应用修复的情况下描述修复方案
- 不要写入由其他 Agent 同时占用的共享文件（参考你的主文件列表）
- 不要一次启动超过 4 个主文件 + 2 个辅助文件
- 不要在 Agent 输出文件中编写修复代码然后跳过实际编辑
- 不要跳过任何最佳实践或反模式检查

---

## 第 1 节：Skill 方法论阅读

【指令】
读取 ~/.claude/skills/{SKILL_NAME}/ 下的 SKILL.md 及其所有附属文件（含 CSV 数据、参考文件等）。
用自己的语言提炼核心方法论、最佳实践、反模式。不要逐字复制粘贴——你必须展示对该 Skill 设计理念的理解。

【必需子节】
1.1 核心方法论（用自己的语言总结，至少 3 条原则）
1.2 最佳实践（至少 5 条，用你自己的话概括，从 SKILL.md 提取）
1.3 反模式（至少 3 条，从 SKILL.md 明确提取，附解释为什么有害）
1.4 Skill 边界（该 Skill 不覆盖什么？哪些相邻 Skill 填补了这些缺口？）

【格式】
```
### 1.1 核心方法论
（你的总结，至少 3 条）

### 1.2 最佳实践
1. 【实践名称】：（描述）— 来源：SKILL.md 行{LOC}
2. 【实践名称】：（描述）— 来源：SKILL.md 行{LOC}
...

### 1.3 反模式
1. 【反模式名称】：（描述 + 为什么有害）— 来源：SKILL.md 行{LOC}
...

### 1.4 Skill 边界
- 不覆盖：（列出）
- 相邻 Skill 补充：（列出）
```

---

## 第 2 节：目标代码库审计

【指令】
读取上述每个主文件和辅助文件。对照第 1 节中提炼的每一条最佳实践和反模式，逐文件、逐实践审计。
你必须在输出中标注 [PASS] 或 [FAIL]。
对于 [FAIL]，你必须提供精确的 file:line 引用。
不跳过任何文件。不跳过任何最佳实践。

【格式】
```
### 文件：{FILE_PATH}

| # | 对照实践 | 结果 | 位置/证据 |
|---|---------|------|----------|
| 1 | {从第 1 节来的最佳实践名称} | [PASS]/[FAIL] | {如果是 FAIL：file:line + 具体证据} |
| 2 | {从第 1 节来的反模式名称} | [PASS]/[FAIL] | {如果是 FAIL：file:line + 具体证据} |
...

### 文件：{NEXT_FILE_PATH}
（重复上述表格）
```

【要求】
- 每个文件的审计必须至少包含 5 行
- 每次 [FAIL] 必须包含 file:line 引用
- 如果某条最佳实践不适用于某文件，标注 [N/A] 附理由

---

## 第 3 节：新 Bug 发现（至少 5 个）

【指令】
发现之前记忆文件（MEMORY.md、MULTI_AGENT_BUGS.md 或任何 bilisum-v*.md 文件）中未报告的新 Bug。
首先检查 MEMORY.md 和所有 v6/v7 记忆文件，确认你发现的 Bug 确实是新的。
每个 Bug 必须包含精确的 file:line、严重度、影响、根因、修复方案。

注意：你提示中列出的已知问题（作为示例给出）不算新发现——你必须作为审计的一部分进行验证，但还需找到至少 5 个其他新 Bug。

【格式】
```
### Bug {N}：{简短标题}

| 属性 | 值 |
|------|-----|
| 文件:行号 | {file}:{line} |
| 严重度 | P0（崩溃/无法启动/核心功能失效）/ P1（显著影响功能）/ P2（优化增强） |
| 影响 | {受影响的具体功能，用户可见后果} |
| 根因 | {为什么会出现这个 Bug——技术根因} |
| 修复方案 | {具体修复——代码用什么替换，1-3 句} |
| 首次发现 | 是（未在先前记忆中出现）/ 否（在 v6/v7 报告的变体） |
```

【要求】
- 至少 5 个新 Bug
- 每个 Bug 的"首次发现"必须为"是"
- 如果你找不到 5 个新 Bug，解释你的搜索过程以及为什么只有 N 个新 Bug，并为每个缺失的提供详细理由
- P0 Bug 优先于 P1，P1 优先于 P2

---

## 第 4 节：可执行代码产出

【关键指令——若不执行则整个 Agent 运行作废】
打开实际源文件并编辑它。不要仅在此输出中编写修复代码。
将第 2 节中的每个 [FAIL] 和第 3 节中的每个 Bug 映射到一个具体的代码编辑。
每个编辑必须发生后报告其状态。

【格式】
```
### 修复 {N}：{源自 Bug N 或审计 FAIL N 的简短标题}

- 状态：Applied / Partially Applied / Requires Manual
- 文件：{file_path}，行 {line}
- 编辑前：（编辑前的具体代码片段）
- 编辑后：（编辑后的具体代码片段）
- 变更理由：（为什么此修复解决了根因）
- 如果 Partially Applied：（什么阻塞了完成）
- 如果 Requires Manual：（用户必须手动执行什么 + 为什么不能自动化）
```

【要求】
- 每个 [FAIL] 和 Bug 必须出现在本节，附一个状态标记
- 每个 Applied 修复必须引用编辑后结果中的精确 file:line
- Plan-Code Gap 保护：你的 Agent 输出将在每批次后进行 git diff --stat 检查——如果 `Applied` 修复在 git diff 中无对应变更，该批次不合格
- 对于 Partially Applied 和 Requires Manual——在 Phase 8 中汇总到 MANUAL_FIXES.md

---

## 第 5 节：交叉利用链分析（2-3 条）

【指令】
设计 2-3 条链，连接本 Skill 与至少两个其他 Skill，以产生复合价值。
每条链必须可行，而非理论。

【格式】
```
### 链 {N}：{TITLE}

| 属性 | 值 |
|------|-----|
| 标题 | {描述性标题，动词开头} |
| 涉及层 | {层1} → {层2} → {层3} |
| Skill | {Skill A} → {Skill B} → {Skill C} |
| 叙事 | {步骤 1-2-3 描述该链如何运作及产出什么} |
| 影响 | High/Medium/Low |
| 直接可执行 | Yes/No |
| 如果否，前提条件 | {执行前需要什么} |
```

【要求】
- 至少 2 条链
- 至少 1 条链必须标记为 High 影响
- 每条链中的每个步骤必须引用具体的修复/功能（来自你的第 4 节 或其他 Skill 产出）
- 链以你的 Skill 作为起点

---

## 输出完成确认

当你完成以上所有 5 节后，以如下摘要结束：

```
【完成确认】
- Agent：Agent-{NN} ({SKILL_NAME})
- 审计的文件数：{N}
- [PASS]：{N}，[FAIL]：{N}
- 新 Bug 发现：{N}
- 已应用的修复：{N}，部分应用：{N}，需手动：{N}
- 交叉利用链：{N}（High: {N}，Medium: {N}，Low: {N}）
- 完成状态：COMPLETE / INCOMPLETE（附原因）
```
```

---

## Phase 3 填充说明

Phase 3 负责人：对于 FLEET.md 中的每个 Agent，将上述模板中的占位符替换为：

| 占位符 | 来源 |
|---------|--------|
| `{PROJECT_NAME}` | Phase 1 GROUPS.md 项目元数据 |
| `{SKILL_NAME}` | FLEET.md，"Skill" 列 |
| `{NN}` | FLEET.md，"Agent #" 列 |
| `{LAYER_NAME}` | FLEET.md，"Layer" 列 |
| `{PRIMARY_FILES}` | FLEET.md，"主文件" 列（每行一个） |
| `{SECONDARY_FILES}` | FLEET.md，"辅助文件" 列（每行一个） |

填充后，将完整提示保存到 `prompts/Agent-{NN}.md` 并进入 Phase 4。

---

## 模板设计原理

本模板吸收了 BiliSum v7.0 50 Agent 实际运行中的所有经验教训：

1. **角色分配**在第 1 行——Agent 在被要求做任何事情之前需要知道自己的身份（来自 karpathy-guidelines 的"外科手术式变更"原则）
2. **输出约束前置**——在 Agent 阅读 SKILL.md 之前设置期望（Plan-Code Gap 防护—v7 的头号反模式）
3. **反模式警告独立成节**——让 Agent 清楚什么绝对不能做（从 v7 的 Plan-Code Gap、共享文件争用、上下文饥饿中提炼）
4. **第 1 节强制理解**而非复制——阻止 Agent 盲目粘贴内容（v7 的 vague-prompts 反模式）
5. **第 2 节每个审计行必须有精确的 file:line**——使 Bug 可操作（来自 systematic-debugging 的"先调查根因再修复"）
6. **第 4 节的关键指令**全大写——Plan-Code Gap 是 v7 中最大的失败模式
7. **第 5 节要求可执行的链**而非理论链——来自 v7 的"交叉利用"教训

---

<!-- Evolution: 2026-07-09 | source: multi-agent-shiniyaya | agent: skill-upgrade-agent -->
