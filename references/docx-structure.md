# 15节中文DOCX报告模板 (DOCX Structure)

> 版本: v1.0.0 | 骨架实现
> 此文件定义了Phase 7生成的中文DOCX报告的结构。

## 15节结构

### 第1节：执行摘要 (Executive Summary)
- 总Agent数、总Bug数、TOP 3发现
- 执行时长、批次统计
- 一句话结论

### 第2节：项目概览
- 项目名称、路径、源文件总数
- 8层架构分布（表格+百分比）

### 第3节：环境与配置
- 可用Skill总数
- batch_size、CPU核心数
- git状态、python-docx版本

### 第4节：8组结果汇总表
- 每组：Agent数、Bug数、链数、通过率
- 颜色编码：绿色≥80%，黄色60-79%，红色<60%

### 第5-12节：各组详细结果（8组×1节）
- 每个Agent的输出摘要
- 发现的关键Bug（含file:line）
- 交叉利用链

### 第13节：交叉利用链矩阵
- N×N矩阵热力图（Skill A→Skill B依赖强度）
- TOP 20链排名表（含5维评分详情）

### 第14节：Bug统计
- 严重度分布饼图（P0/P1/P2）
- 架构层分布柱状图
- Top 10高频Bug类型

### 第15节：执行路线图
- 按优先级排序的修复计划（5周）
- 每周目标+里程碑+依赖

## 生成命令

```python
python scripts/generate-report.py \
  --bugs MULTI_AGENT_BUGS.md \
  --chains MULTI_AGENT_CHAINS.md \
  --groups GROUPS.md \
  --output REPORT.docx
```

## 格式规范

- 字体：微软雅黑 (标题14pt，正文11pt)
- 表格：浅蓝标题行 (#E3F2FD)，边框1pt
- 页码：页脚居中
- 封面：标题+日期+版本号
