# Skill使用判定 (Skill Usage Verdict)

> 版本: v1.0.0 | 骨架实现
> 审计28个Skill的四级判定和优先级排序

## 四级判定体系

| 判定 | 英文 | 含义 | 数量 |
|------|------|------|------|
| **核心使用** | Core Use | 方法论直接编入SKILL.md Hard Rules | 15 |
| **重要使用** | Important Use | 编入references/作为补充材料 | 7 |
| **参考使用** | Reference Use | 设计灵感，不直接编入 | 2 |
| **暂不使用** | Deferred | 单工具/平台特定/不适用 | 4 |

## 完整28 Skill判定表

### Core Use (15)

| Skill | 提取元素 | 在SKILL.md的位置 |
|-------|---------|-----------------|
| systematic-debugging | Hard Rule 10: 先调查根因再修复 | Hard Rules |
| diagnosing-bugs | Hard Rule 11: 反馈循环紧密度 | Hard Rules |
| debugging-and-error-recovery | Hard Rule 12: 错误输出不可信 + Rule 15: Stop-the-Line | Hard Rules |
| debugging-strategies | ErrorRingBuffer + 5类错误操作手册 + traceId/spanId日志 | P0优先级表 |
| code-review | 双轴并行审查(标准+规范) | P1优先级表 |
| autoreview | 范围治理者(scope governor) | P1优先级表 |
| codebase-design | DESIGN-IT-TWICE并行设计 | P2优先级表 |
| tdd | Hard Rule 13: 不测试私有方法 | Hard Rules |
| karpathy-guidelines | Hard Rule 7+8+14: 外科手术变更+不推测+先思考 | Hard Rules |
| gh-issues | Claim去重 + 8并行worker | P1优先级表 |
| taskflow | 任务生命周期管理 | P0优先级表 |
| planning-with-files | Hard Rule 16: 3-Strike升级协议 | Hard Rules |
| writing-plans | Consumes:/Produces: 契约模式 | P1优先级表 |
| self-improving-agent | Evolution标记 + 4阶段改进循环 | 记忆机制 |
| security-triage | CVSS 3.1→任务紧迫度 | P1优先级表 |

### Important Use (7)

| Skill | 提取模式 | 使用场景 |
|-------|---------|---------|
| skill-vetter | 权限风险矩阵+5级信任层次 | Phase 2 Skill验证 |
| auditing-python-security | Bandit+Semgrep安全扫描 | Phase 4语法验证后 |
| refactoring | 分离重构和新功能 | Hard Rule 9 |
| code-simplifier | 代码精简单一化 | Phase 8清理 |
| dependency-management | 依赖版本锁定 | Phase 0环境检查 |
| cross-platform-compatibility | 跨平台路径/API | Phase 0+Phase 4 |
| setup-pre-commit | Git hooks自动化 | P2优先级表 |

### Reference Use (2)

| Skill | 参考内容 | 使用方式 |
|-------|---------|---------|
| requesting-code-review | 审查请求格式 | agent-prompt-template.md设计参考 |
| writing-plans(extra modes) | 额外执行模式 | plan-creation-template.md设计参考 |

### Deferred (4)

| Skill | 原因 |
|-------|------|
| python-debugpy | 单工具（debugpy特定） |
| node-inspect-debugger | 单工具（Node.js特定） |
| argent-metro-debugger | 单工具（Metro特定） |
| resolving-merge-conflicts | 极窄场景 |

## 优先级排序

| 优先级 | Skill | 执行批次 | 理由 |
|--------|-------|---------|------|
| P0 | systematic-debugging | Batch 1 | 调试方法论是所有修复的基础 |
| P0 | diagnosing-bugs | Batch 1 | 诊断循环减少无效修复 |
| P0 | debugging-strategies | Batch 1 | 错误RingBuffer + 指纹去重 |
| P0 | karpathy-guidelines | Batch 1 | 指导所有Agent的代码行为 |
| P0 | taskflow | Batch 1 | 管理Agent工作流生命周期 |
| P0 | planning-with-files | Batch 1 | 文件持久化+会话恢复 |
| P1 | code-review | Batch 2 | 双轴并行审查 |
| P1 | autoreview | Batch 2 | 范围治理 |
| P1 | skill-vetter | Batch 2 | Skill安全验证 |
| P1 | security-triage | Batch 2 | 安全优先级 |
| P1 | gh-issues | Batch 2 | Claim去重 |
| P1 | writing-plans | Batch 2 | 契约模式 |
| P1 | dependency-management | Batch 2 | 依赖审计 |
| P2 | codebase-design | Batch 3 | 接口设计 |
| P2 | tdd | Batch 3 | 测试驱动 |
| P2 | refactoring | Batch 3 | 代码清理 |
| P2 | code-simplifier | Batch 3 | 代码精简 |
| P2 | self-improving-agent | Batch 3 | 自我改进 |
| P2 | setup-pre-commit | Batch 3 | 自动化 |
