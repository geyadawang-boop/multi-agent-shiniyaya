---
name: multi-agent-shiniyaya-groups
description: "multi-agent-shiniyaya 架构层分类和 skill 映射记忆 v1.0.0 (2026-07-09)"
metadata:
  type: project
  originSessionId: agent-skill-skill-bug-skill-skill-skill-async-wave
  status: verified-final
  integrity: "MEMORY_INTEGRITY_PASS: true"
---

<!-- Evolution: 2026-07-09 | source: multi-agent-shiniyaya | agent: Agent-final-fix -->

# multi-agent-shiniyaya — 架构层分类

## 8 层架构分类法

| 层 | 名称 | 范围 | 典型 Skill |
|----|------|------|-----------|
| 1 | 前端与 UI 设计 | CSS/HTML/客户端JS/设计Token/动画/无障碍 | css-animation-creator, design-system, frontend-design, ui-ux-pro-max-skill, visual-designer, impeccable, taste-skill, anthropic-frontend-design |
| 2 | 后端与 API | 路由/中间件/依赖注入/错误处理/跨平台 | fastapi, fastapi-python, fastapi-templates, python-error-handling, python-venv-manager, dependency-management, cross-platform-compatibility |
| 3 | AI/LLM 核心 | 模型API/Prompt工程/摘要/验证/成本追踪 | claude-api, prompt-engineer, prompt-optimizer, summarize, oracle, self-improving-agent, model-usage, smart-categorize |
| 4 | 集成与外部 API | 第三方API客户端/数据获取/内容提取 | bilibili-source, firecrawl-search, youtube-summarizer 等 |
| 5 | 安全 | 认证/加密/CSP/输入消毒/秘钥管理 | electron-security, auditing-python-security, security-triage, dotenv, skill-vetter |
| 6 | 数据库与存储 | ORM/查询优化/迁移/RAG/向量搜索 | sqlite-best-practices, semantic-search, rag-eval, bilibili-rag-deploy |
| 7 | 测试与调试 | 测试基础设施/TDD/代码审查/系统调试/CI | tdd, code-review, debugging-strategies, systematic-debugging, diagnosing-bugs |
| 8 | 架构与重构 | 模块设计/接口设计/重构/领域建模 | refactoring, codebase-design, design-an-interface, domain-modeling, wayfinder |

## 自定义规则

1. 某层源文件 < 3 → 合并到最近邻层
2. 某层源文件 > 20 → 拆分子层
3. 每层 Skill 数 = ceiling(源文件数/2)，上限 8，下限 3
4. 无 AI/LLM 代码的项目 → 删除第 3 层
5. 无数据库的项目 → 第 6 层合并到第 2 层

## 28 Skill 使用判定（注：非32，CHANGELOG已修正）

| Skill | 判定 | 优先级 |
|-------|------|--------|
| systematic-debugging | Core Use | P0 |
| diagnosing-bugs | Core Use | P0 |
| debugging-strategies | Core Use | P0 |
| code-review | Core Use | P0 |
| autoreview | Core Use | P1 |
| codebase-design | Core Use | P1 |
| tdd | Core Use | P1 |
| karpathy-guidelines | Core Use | P0 |
| gh-issues | Core Use | P1 |
| taskflow | Core Use | P0 |
| planning-with-files | Core Use | P0 |
| writing-plans | Core Use | P1 |
| self-improving-agent | Core Use | P2 |
| skill-vetter | Core Use | P1 |
| security-triage | Core Use | P1 |
| debugging-and-error-recovery | Important | P1 |
| auditing-python-security | Important | P1 |
| refactoring | Important | P2 |
| code-simplifier | Important | P2 |
| dependency-management | Important | P1 |
| cross-platform-compatibility | Important | P1 |
| setup-pre-commit | Important | P2 |
| requesting-code-review | Reference | — |
| writing-plans (额外模式) | Reference | — |
| python-debugpy | Deferred | — |
| node-inspect-debugger | Deferred | — |
| argent-metro-debugger | Deferred | — |
| resolving-merge-conflicts | Deferred | — |

**Why:** 从 BiliSum v7.0 50 Agent 深度重开发实战中提炼。四级判定基于：通用多代理编排模式 (Core)、可复用但以特定项目为中心 (Important)、设计灵感 (Reference)、单工具/平台特定/无编排价值 (Deferred)。

**How to apply:** 每次触发 multi-agent-shiniyaya 时，依据本记忆文件确定目标项目的架构层分类和 Skill 映射，优先使用 Core Use 的 Skill 分配 Agent。
