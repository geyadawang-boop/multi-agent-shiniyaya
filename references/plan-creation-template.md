# 计划创建模板 (Plan Creation Template)

> 来源：从 `writing-plans` Skill 导入的完整计划编写方法论，适配 multi-agent-shiniyaya 的 8 阶段工作流
> 版本：v1.0.0 | 创建：2026-07-09 | 来源：writing-plans SKILL.md

---

## 1. 计划文档头部模板

每个计划必须以以下头部开始：

```markdown
# [功能名称] 实施计划

> **面向Agent执行者：** 必须使用 multi-agent-shiniyaya 的 Agent 分批并发模式或单 Agent 顺序执行模式来逐任务实施本计划。步骤使用 `- [ ]` 复选框语法追踪进度。

**目标：** [一句话描述本计划要构建什么]

**架构：** [2-3句话描述技术方案和设计思路]

**技术栈：** [关键技术/库/框架]

**范围：** [涉及的文件数量、预估任务数、预估时间]

**文件结构图：**
- 新建：`exact/path/to/file.py` — [职责说明]
- 修改：`exact/path/to/existing.py` — [变更说明]
- 测试：`tests/exact/path/to/test.py` — [测试覆盖说明]

## 全局约束

[从需求规格中逐条复制的项目级约束 — 版本下限、依赖限制、命名规范、平台要求等 — 每行一条，使用精确值。每个任务的隐含需求都包含本节。]

---
```

### 头部字段说明

| 字段 | 要求 | 示例 |
|------|------|------|
| **功能名称** | 清晰、可识别、不超过一行 | `用户认证模块` |
| **目标** | 一句话，包含"做什么"和"为谁做" | `为后台管理员构建基于JWT的登录认证系统` |
| **架构** | 2-3句话，说明核心设计决策 | `采用中间件模式拦截请求，Token存储在Redis中，刷新令牌通过httpOnly cookie传递` |
| **技术栈** | 精确到版本号 | `Python 3.10+, FastAPI 0.100+, Redis 5.0+, PyJWT 2.8+` |
| **文件结构图** | 每个文件一行，标注职责和类型（新建/修改/测试） | 见上方模板 |
| **任务数估算** | 每个任务2-5分钟，据此反推总任务数 | `预估 12 个任务，约 40-60 分钟` |
| **全局约束** | 从需求文档逐字复制，不可遗漏 | `Python >= 3.10；禁止引入新的第三方依赖；所有API端点必须以 /api/v1/ 开头` |

---

## 2. 任务接口契约 (Task Interface Contracts)

每个任务必须声明 **消费 (Consumes)** 和 **产出 (Produces)** 两个接口块，定义本任务与相邻任务之间的数据依赖。

### 模板

```markdown
### 任务 N: [组件名称]

**文件：**
- 新建：`exact/path/to/file.py`
- 修改：`exact/path/to/existing.py:123-145`
- 测试：`tests/exact/path/to/test.py`

**接口契约：**
- 消费 (Consumes)：[本任务依赖的前序任务产出 — 精确的函数签名、类型、数据结构]
  - 来自任务 N-1：`UserSchema(name: str, email: str) -> dict`
  - 来自任务 N-2：`hash_password(raw: str) -> str`

- 产出 (Produces)：[本任务提供给后续任务的接口 — 精确的函数名、参数类型、返回类型]
  - `create_user(db: Session, schema: UserSchema) -> User`
  - `authenticate_user(db: Session, email: str, password: str) -> Optional[User]`

> 注意：任务执行者只看到自己的任务内容。消费/产出块是他们了解相邻任务接口的唯一途径。
```

### 接口契约规则

1. **消费块**：列出本任务实现代码中会调用的所有外部函数/类/类型，标注来源任务编号
2. **产出块**：列出本任务完成后对外暴露的所有公共接口，含完整类型签名
3. **类型必须是精确的**：`str` 而非 `string`，`Optional[User]` 而非 `User or null`
4. **不引用未定义的类型**：如果一个类型由本任务定义，也必须在产出块中声明

---

## 3. 任务分解规则

### 3.1 粒度原则：一口能吃下 (Bite-Sized)

每个步骤是**一个动作**，耗时 **2-5 分钟**。将一个完整功能拆分为最小可验证单元：

```markdown
- [ ] **步骤1：编写失败测试**
- [ ] **步骤2：运行测试确认失败**
- [ ] **步骤3：编写最小实现使测试通过**
- [ ] **步骤4：运行测试确认通过**
- [ ] **步骤5：提交**
```

### 3.2 一步一个动作 (One Action Per Step)

| 好的步骤 | 坏的步骤 |
|---------|---------|
| `在 tests/test_auth.py 中编写 test_login_success` | `实现登录功能并写测试` |
| `运行 pytest tests/test_auth.py::test_login_success -v` | `测试一下看对不对` |
| `git commit -m "feat: add JWT token generation"` | `提交所有改动` |

### 3.3 禁止占位符 (No TBD/TODO)

以下是**计划失败**的标志，绝不能出现：

- `TBD`、`TODO`、`稍后实现`、`待补充`
- `添加适当的错误处理` / `添加验证逻辑` / `处理边界情况`
- `为上述代码编写测试`（但没有给出实际测试代码）
- `类似于任务N`（必须重复完整代码 — 执行者可能乱序阅读）
- 描述做什么但不展示怎么做的步骤（代码步骤必须有代码块）
- 引用了其他任务未定义的类型、函数或方法

### 3.4 每个步骤必须有完整代码

```markdown
- [ ] **步骤1：编写失败测试**

```python
# tests/test_auth.py
def test_generate_token_returns_jwt():
    from src.auth import generate_token
    token = generate_token(user_id=1)
    assert token.count(".") == 2  # JWT 有三个部分，用 . 分隔
    assert len(token) > 50
```

- [ ] **步骤2：运行测试确认失败**

运行：`pytest tests/test_auth.py::test_generate_token_returns_jwt -v`
预期：`FAILED — ModuleNotFoundError: No module named 'src.auth'`
```

### 3.5 任务右尺寸 (Task Right-Sizing)

一个任务是**最小的可独立测试、值得独立审查的单元**。边界判断标准：

- **合入**：配置、脚手架、文档步骤 → 合入依赖它们的任务
- **拆分**：两个相邻任务可以被审查者独立接受/拒绝 → 拆分为独立任务
- **每个任务以可独立验证的产出结束**

---

## 4. 自审查清单 (Self-Review Checklist)

计划写完后，以全新眼光对照需求文档逐项核查。这是**你自己运行的检查表**，不需要启动子Agent。

### 4.1 需求覆盖 (Spec Coverage)

逐项扫描需求文档的每个章节/需求。能否指到实现它的具体任务？

```
需求: "用户登录失败3次后锁定账户15分钟"
  → 任务 7: 登录失败计数器       [覆盖]
  → 任务 8: 账户锁定与自动解锁   [覆盖]
  → 任务 9: 锁定期间拒绝登录     [覆盖]

需求: "支持Google OAuth登录"
  → ???                           [缺口！]
```

**列出所有缺口，立即补充任务。**

### 4.2 占位符扫描 (Placeholder Scan)

在计划文档中搜索以下关键词，逐一修复：

| 搜索词 | 如果找到 |
|--------|---------|
| `TBD`、`TODO`、`待定`、`稍后` | 用实际内容替换 |
| `适当的`、`相应的`、`必要的` + 名词 | 精确描述具体内容 |
| `类似任务N` | 完整复制代码，不引用 |
| 描述性文字后没有代码块 | 补充实际代码 |

### 4.3 类型一致性 (Type Consistency)

交叉核对所有任务的**消费/产出**签名：

- 任务3中产出 `createToken(userId: str)`，任务7中消费 `create_token(user_id: int)` → **签名不匹配，是Bug**
- 任务5中产出 `User.email: str`，任务9中消费 `User.email_address: str` → **属性名不一致，是Bug**
- 任务2中产出函数未被任何后续任务消费 → **多余产物或遗漏消费**

**如发现问题，直接修改。不需要重新审查 — 修完即走。**

---

## 5. 两种执行模式

计划保存后，向用户提供执行方式选择：

---

### 模式A：Agent分批并发执行（推荐）

**适用场景**：任务量 > 10 个，需要多Agent并行加速

**流程**：

1. 将计划中的任务按依赖关系分组为批次
2. 每个任务启动一个独立子Agent执行
3. 批次内所有Agent并行运行
4. 每批完成后进行语法验证和审查
5. 通过后进入下一批

**调用规范**：
- 使用 multi-agent-shiniyaya 的 Phase 3-4 流程
- batch_size = max(1, min(16, cpu_cores - 2))
- 每批完成后必须通过语法门控（`python -m py_compile *.py`）
- 超时10分钟的Agent标记error并启动替换

**优势**：
- 上下文隔离：每个Agent只看自己的任务
- 快速迭代：同批任务并行执行
- 审查节点：批次间有自然的审查断点
- 失败隔离：单个Agent失败不影响同批其他Agent

---

### 模式B：单Agent顺序执行

**适用场景**：任务量 <= 10 个，或任务之间有严格的线性依赖

**流程**：

1. 在当前会话中按任务编号顺序执行
2. 每个任务完成后进行检查点验证
3. 每3-5个任务提交一次

**调用规范**：
- 使用 multi-agent-shiniyaya 的 Phase 3 单Agent模式
- 严格按任务顺序执行
- 检查点：每完成一个任务，验证其产出接口

**优势**：
- 状态连续：前后文完整保留
- 简单直接：无并发协调开销
- 适用小规模：小计划无需分批

---

### 执行模式选择对话模板

```
"计划已完成，保存在 `[路径]`。两种执行方式可选：

1. Agent分批并发（推荐）— 每批 N 个Agent并行，批间审查
2. 顺序执行 — 在当前会话中逐任务执行，适合小规模计划

选择哪种？"
```

---

## 6. 与 multi-agent-shiniyaya 阶段集成

### 6.1 插入位置

本计划创建模板在 multi-agent-shiniyaya 的 8 阶段工作流中的插入点：

```text
Phase 1: 项目发现 → GROUPS.md (8层架构分类)
    ↓
[计划创建阶段] ← 本模板在此插入
    ↓
Phase 2: Agent分配 → FLEET.md (Agent-Skill-文件映射表)
    ↓
Phase 3-8: (后续流程不变)
```

### 6.2 计划创建阶段详细流程

**输入**：Phase 1 产出的 `GROUPS.md`（包含架构层分类和Skill映射）

**流程**：

1. **读取 GROUPS.md**，获取每个架构层的：
   - 源文件列表
   - 分配的Skill列表
   - 优先级标记（P0/P1/P2）

2. **为每个架构层编写子计划**：
   - 使用本模板的**计划文档头部**格式
   - 为该层的每个Skill编写**任务接口契约**（消费/产出）
   - 任务粒度：每个Skill对应1-3个任务，每个任务2-5分钟

3. **声明层间依赖**：
   - 某层任务消费其他层的产出 → 在消费块中标注来源层
   - 产出被其他层消费 → 在产出块中标注目标层

4. **运行自审查清单**：
   - 需求覆盖：GROUPS.md中的每层文件是否都有对应任务
   - 占位符扫描：计划中无TBD/TODO
   - 类型一致性：跨层消费/产出签名匹配

5. **确定执行模式**：
   - P0层（核心功能）→ Agent分批并发
   - P1/P2层（增强优化）→ 可顺序或分批
   - 告知用户并等待确认

6. **产出**：`PLAN.md`（或 `plans/YYYY-MM-DD-<layer>-plan.md`）

**输出内容**：
- 每个架构层的任务列表（含消费/产出接口）
- 跨层依赖图
- 预估Agent数量和时间
- 执行模式建议

### 6.3 计划到 FLEET.md 的映射

计划创建阶段完成后，将产出直接接入 Phase 2：

| 计划中的元素 | 映射到 FLEET.md 中的字段 |
|-------------|------------------------|
| 任务编号 | Agent编号（Agent-NN） |
| 任务的**文件**块 | Agent的**主文件**列表（2-4个） |
| 任务的**消费**块 | Agent的**前置依赖**（来自哪个Agent） |
| 任务的**产出**块 | Agent的**交付物**清单 |
| 架构层归属 | FLEET.md 的**层级**列 |
| 优先级 | FLEET.md 的**优先级**列（P0/P1/P2） |
| 预估时间 | FLEET.md 的**预估耗时**列 |
| 层间依赖 | FLEET.md 的**批次分配**依据 |

### 6.4 集成示例

假设 GROUPS.md 中"后端与API"层有 3 个Skill、6 个源文件：

```markdown
## 层: 后端与API (优先级: P0)

### 任务 1: 审计 src/api/auth.py（Skill: systematic-debugging）

**文件：**
- 修改：`src/api/auth.py`
- 参考：`src/models/user.py`（辅助文件）

**接口契约：**
- 消费 (Consumes)：无（本层首个任务）
- 产出 (Produces)：
  - `AuthAuditReport(file: str, issues: list[Issue]) -> dict`
  - `Issue(severity: str, line: int, description: str, fix: str)`

---

### 任务 2: 修复 src/api/middleware.py（Skill: diagnosing-bugs）

**文件：**
- 修改：`src/api/middleware.py`
- 参考：`src/api/auth.py`（辅助文件，来自任务1）

**接口契约：**
- 消费 (Consumes)：
  - 来自任务1：`AuthAuditReport.issues[].fix` — 认证相关修复建议
- 产出 (Produces)：
  - `MiddlewareFixLog(file: str, applied: list[str], skipped: list[str]) -> dict`
```

以上任务-1 和任务-2 将映射到 FLEET.md 的 Agent-01 和 Agent-02。

---

## 7. 快速参考卡片

### 计划编写前检查

- [ ] 已读取 GROUPS.md（架构层分类和Skill映射）
- [ ] 已确认每层的优先级（P0/P1/P2）
- [ ] 已了解项目全局约束（版本、依赖、平台要求）

### 计划编写中检查

- [ ] 每个任务有精确的文件路径
- [ ] 每个任务有消费/产出接口块
- [ ] 每个步骤是一个动作（2-5分钟）
- [ ] 每个代码步骤有完整代码
- [ ] 无 TBD/TODO/占位符
- [ ] 无"类似任务N"引用

### 计划编写后检查

- [ ] 需求覆盖：GROUPS.md 的每层都有对应任务
- [ ] 占位符清零：全文无 TBD/TODO
- [ ] 类型一致：跨任务消费/产出签名匹配
- [ ] 执行模式已确定并告知用户

---

> **关联文档：**
> - `writing-plans/SKILL.md` — 本模板的方法论来源
> - `multi-agent-shiniyaya/SKILL.md` — 8 阶段工作流总纲
> - `references/agent-prompt-template.md` — Agent Prompt 5 节标准模板
> - `references/group-taxonomy.md` — 8 层架构分类法
> - `references/batch-size-formula.md` — 并发公式
> - `references/verification-protocol.md` — 3 轮验证协议
