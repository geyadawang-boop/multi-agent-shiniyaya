# 批次大小公式 (Batch Size Formula)

> 版本: v1.0.0 | 骨架实现

## 核心公式

```
batch_size = max(1, min(16, cpu_cores - 2))
```

## 跨平台cpu_cores获取

| 平台 | 命令 |
|------|------|
| Windows | `wmic cpu get NumberOfCores` 或 `os.cpu_count()` |
| Linux | `nproc` |
| macOS | `sysctl -n hw.ncpu` |

无法获取时默认 cpu_cores = 4，即 batch_size = 2。

## 冲突预防

### 文件分配唯一性
- FLEET.md 中每个源文件只分配给一个Agent
- 同批次Agent之间禁止共享文件写入权
- 每批后 `git diff --name-only` 检测文件冲突

### 顺序依赖
- 如果Skill A的产出是Skill B的输入，则A必须在B之前执行
- 跨批次依赖：标记在FLEET.md的"前置批次"列
- 循环依赖检测：Phase 2自动扫描并报告

## 示例

| cpu_cores | batch_size | 50 Agent总批数 |
|-----------|-----------|---------------|
| 2 (双核) | max(1, min(16, 0)) = 1 | 50批 |
| 4 (常见笔记本) | max(1, min(16, 2)) = 2 | 25批 |
| 8 (常见台式) | max(1, min(16, 6)) = 6 | 9批 |
| 16+ (高端) | max(1, min(16, 14)) = 14 | 4批 |
