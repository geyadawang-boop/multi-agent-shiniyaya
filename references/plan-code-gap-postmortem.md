# Plan-Code Gap事后分析 (Plan-Code Gap Postmortem)

> 版本: v1.0.0 | 骨架实现
> 来源: BiliSum v7.1核心教训

## 什么是Plan-Code Gap

Plan-Code Gap是指Agent在输出中描述了修复方案，但**未实际修改源文件**。这是v7.0→v7.1过渡中发现的最严重问题。

## v7.1案例分析

### 发现过程
v7.0期间，50个Agent产出了250+修复方案，但v7.1审计发现：
- **Applied**: 约40%的修复实际写入了源文件
- **Partially Applied**: 约35%的修复部分写入（代码片段写入但未集成）
- **Requires Manual**: 约25%的修复仅在Agent输出中描述，从未应用

### 根因
1. Agent提示中"write executable code"措辞模糊 — Agent理解为"写代码在输出中"
2. 没有强制要求在prompt中明确指示"打开实际源文件并编辑它"
3. 缺少聚合后的git diff强制验证

## 解决方案（已纳入Hard Rules）

### Rule 2: Plan-Code Gap防护
每个修复必须应用到实际源文件，报告status为 `Applied` / `Partially Applied` / `Requires Manual`

### Agent Prompt Section 4关键指示
```
CRITICAL: 打开实际源文件并编辑它。不要仅在此输出中编写修复代码。
```

### Phase 5验证
每批后执行 `git diff --stat` 验证源文件确实被修改。如项目无git，使用 `diff -r` 对比修复前后文件变化。

### Phase 8处理
- `Partially Applied`: 识别阻塞原因，尝试剩余修复
- `Requires Manual`: 写入MANUAL_FIXES.md（文件+行号+问题+建议修复+原因说明）

## 预防检查清单

- [ ] 每个Agent Prompt的Section 4包含"打开实际源文件并编辑它"指示
- [ ] 每批后至少1个git diff检查
- [ ] Phase 5 Bug聚合时验证修复文件列表
- [ ] 不允许Agent仅在输出中写"建议的修复"
