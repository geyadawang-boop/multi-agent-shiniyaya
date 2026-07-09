# multi-agent-shiniyaya

> **Skill 名称**: multi-agent-shiniyaya
> **版本**: v1.0.1
> **创建时间**: 2026-07-09
> **来源**: 从 BiliSum v7.0 50 Agent 深度重开发实战中提炼

---

## 这是什么

`multi-agent-shiniyaya` 是一个 Claude Code Skill，封装了经过实战验证的多 Agent 并行深度开发方法论。当用户提出"深度开发"、"继续优化"、"全面扫描代码"、"对所有 skill 同时开发"等请求时，本 Skill 自动触发，提供：

1. **8 层架构分类法** — 将目标项目按架构层分类（前端/后端/AI/集成/安全/数据库/测试/架构）
2. **Agent-Skill 自动分配** — 将可用 Skill 映射到各架构层，生成 FLEET.md 分配表
3. **分批并发启动** — 按 batch_size 公式分批启动 Agent，防止文件冲突
4. **结果聚合去重** — 从所有 Agent 输出中收集 Bug、交叉利用链，去重后生成 MULTI_AGENT_BUGS.md + MULTI_AGENT_CHAINS.md
5. **DOCX 报告生成** — 15 节中文 WORD 报告到桌面
6. **3 轮记忆完整性验证** — 确保记忆文件一致性

---

## 使用方式

### 触发词

当用户消息中包含以下任一短语时，自动加载本 Skill：

**深度开发触发（A类）**:
"深度开发"、"多agent"、"全面扫描代码"、"对所有skill进行开发"、"交叉利用"、"继续深入"、"汇总后写入桌面并写入记忆"、"把计划表以docx文件的格式发送到桌面供我阅读"

**代码审计触发（B类）**:
"对bug的扫描"、"用表格一一标注出所有skill的使用情况"、"全面扫描代码"、"全面扫描项目"、"全面审计代码库"、"全量审计"

**产物应用触发（C类）**:
"把skill开发出来的产物可利用的部分使用进我们的软件中"、"对优化前的代码和功能与优化后的进行对比"

**安全与兼容触发（D类）**:
"防止出现代码冲突"、"不要出现某个文件被多个agent同时进行"、"模型兼容的问题"

**进度与报告触发（E类）**:
"每次修复完成请汇报我仍有哪些任务未完成"、"防止任务遗漏"、"反馈的描述你应当翻译为中文"

**Skill创建触发（F类）**:
"在多agent编排中提取skill"、"为我们创建skill"、"skill升级"、"优化multi-agent"、"检查skill质量"

**计划管理触发（G类，P0优先级）**:
"把bug加入计划列表"、"更新计划列表"、"把任务加入计划"、"更新GROUPS"、"更新FLEET"、"备份这个对话内容和记忆"、"导出docx报告"

### 执行流程

1. Phase 0: 环境检查（Skill/git/python-docx）
2. Phase 1: 项目发现 (GROUPS.md) → 🔴 CHECKPOINT 用户确认
3. Phase 2: Agent-Skill 分配 (FLEET.md) → 🔴 CHECKPOINT 用户确认
4. Phase 3: 生成 Agent Prompt → Phase 4: 分批启动（每批前展示文件清单）
5. Phase 5: 结果聚合去重 → Phase 6: 验证（3轮）
6. Phase 7: DOCX 报告 → Phase 8: 代码应用+清理

### 记忆文件

每次执行自动写入 4 个记忆文件：
- `MULTI_AGENT_GROUPS.md` — 架构层分类和 skill 映射
- `MULTI_AGENT_FLEET.md` — agent 分配表
- `MULTI_AGENT_BUGS.md` — 去重 bug 清单
- `MULTI_AGENT_CHAINS.md` — TOP 20 交叉利用链

---

## 文件结构

> 注：标注 `*` 的文件为运行时产物（执行时自动生成），标注 `(骨架)` 的文件为待实现的占位。

```
multi-agent-shiniyaya/
  SKILL.md                          (核心工作流，Phase 0-8 + 16 Hard Rules + 9 Anti-patterns)
  CHANGELOG.md                      (更新日志)
  README.md                         (使用说明 — 本文件)
  gen_docx.py                       (一次性计划DOCX生成器)
  multi-agent-shiniyaya_skill_plan_20260709.docx  (初始计划DOCX)
  references/
    agent-prompt-template.md        (5节标准Agent Prompt模板)
    plan-creation-template.md       (计划创建模板 — 从writing-plans导入)
    skill-upgrade-protocol.md       (Skill升级同步协议)
    group-taxonomy.md               (骨架)
    batch-size-formula.md           (骨架)
    docx-structure.md               (骨架)
    verification-protocol.md        (骨架)
    plan-code-gap-postmortem.md     (骨架)
    skill-usage-verdict.md          (骨架)
  scripts/
    aggregate.py                    (骨架)
    generate-report.py              (骨架)
    progress-dashboard.py           (骨架)
  memory/
    MULTI_AGENT_GROUPS.md           (架构层分类和skill映射)
    MULTI_AGENT_FLEET.md            *运行时产物
    MULTI_AGENT_BUGS.md             *运行时产物
    MULTI_AGENT_CHAINS.md           *运行时产物
```

---

## 关键设计原则

### Hard Rules (不可违反)
- 每个 Agent 的分析报告写入隔离文件，代码修复直接写入分配的源文件（由 FLEET.md 强制唯一分配）
- 每个修复必须应用到实际源文件（报告 status: Applied/Partially Applied/Requires Manual）
- batch_size = max(1, min(16, cpu_cores - 2))，绝不超出
- 每批完成后立即语法验证，不通过不进入下一批
- MEMORY.md 是进度唯一真实来源，Phase 1/2 必须经用户确认，Phase 4 每批启动前展示文件清单

### 优先级体系
- **P0 立即执行**: 崩溃/无法启动/核心功能失效 → Batch 1
- **P1 高优先级**: 错误处理/性能/安全 → Batch 2
- **P2 优化增强**: UI/UX/代码质量 → Batch 3

### Anti-patterns (反模式 — 不能做的事，共9条)
- Plan-Code Gap: 修复写到 Agent 输出而不改源文件
- Shared File Contention: 同批两个 Agent 写同一文件
- Batch Bloat: 一次性启动所有 Agent
- One-pass Memory: 写一次记忆再不改
- Context-starvation: 一个 Agent 超过 4 个主文件 + 2 个辅助文件
- Vague Prompts: "审查代码找问题"（缺少 5 节模板）
- Silent Failure: 死掉的 Agent 被忽略（最多替换 2 次）
- Single-layer Myopia: Agent 只看自己层（需相邻层辅助文件）
- Replacement Loop: Agent 无限替换循环（最多 2 次）

---

## 安装

### 安装到 Claude Code
```bash
cp -r ~/Desktop/multi-agent-shiniyaya ~/.agents/skills/multi-agent-shiniyaya
```

### GitHub 导入准备
桌面文件夹包含完整源代码，可直接用于：
```bash
git init
git add .
git commit -m "multi-agent-shiniyaya: multi-agent orchestration skill v1.0"
git remote add origin <your-repo-url>
git push -u origin main
```

---

## 更新日志

参见 [CHANGELOG.md](./CHANGELOG.md)
