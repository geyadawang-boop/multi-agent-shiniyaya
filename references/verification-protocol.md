# 3轮验证协议 (Verification Protocol)

> 版本: v1.0.0 | 骨架实现
> 此文件定义了Phase 6的3轮验证协议。

## 第1轮：每批语法验证

### 执行时机
每批次所有Agent完成后立即执行

### 验证步骤
1. 语法检查：按项目语言自动选择验证工具
   - Python: `python -m py_compile *.py`
   - TypeScript: `npx tsc --noEmit`
   - JavaScript: `npx eslint`
   - Go: `go vet ./...`
   - 无匹配时跳过并警告用户
2. 健康检查：确认所有Agent输出文件存在且非空
3. 冒烟测试：如有测试套件，运行快速冒烟测试

### 失败处理
- 语法失败 → Rule 15: 回退上一批次，诊断根因，修复后重新验证
- 输出文件缺失 → 标记对应Agent为error，启动替换Agent（最多2次）
- 冒烟测试失败 → 报告用户，询问是否继续下一批

## 第2轮：聚合后计数验证

### 执行时机
Phase 5结果聚合完成后

### 验证步骤
1. Bug计数一致性：sum(Agent输出Bug数) ≈ 去重后的MULTI_AGENT_BUGS.md条目数 + 标记为重复的数量
2. 链计数一致性：sum(Agent输出链数) ≥ 去重合成后的TOP 20链数
3. git diff验证：`git diff --name-only` 确认无文件被多个Agent修改

### 通过标准
- Bug去重率在20%-80%之间（过高=Agent过度重叠，过低=覆盖不足）
- 链合成通过率≥80%
- 零文件冲突

## 第3轮：记忆完整性验证

### 执行时机
Phase 6第2轮通过后

### 验证步骤
1. Agent计数：Agent总数 = FLEET.md列数 = 所有outputs/文件数
2. Bug计数一致性：MULTI_AGENT_BUGS.md条目数 = MEMORY.md记录的Bug数
3. 链计数一致性：MULTI_AGENT_CHAINS.md条目数 = MEMORY.md记录的链数
4. 跨文件一致性：每个已修复Bug在源文件中确实被修改（git diff验证）

### 通过标准
- 所有4项检查通过
- 差异>5%时标记为失败，需手动审查

### 通过后操作
- 所有记忆文件标记为 verified-final
- 写入 `MEMORY.md: MEMORY_INTEGRITY_PASS: true`
