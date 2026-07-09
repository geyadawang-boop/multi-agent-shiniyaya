#!/usr/bin/env python3
"""
aggregate.py — Bug去重+链合成引擎
Phase 5: 收集所有Agent输出→去重→聚合→写入MULTI_AGENT_BUGS.md和MULTI_AGENT_CHAINS.md

版本: v1.0.0 | 骨架实现
"""

import sys
import yaml
from pathlib import Path
from collections import defaultdict

def load_bug_files(outputs_dir: Path) -> list[dict]:
    """加载所有Agent的bugs.yaml文件"""
    bugs = []
    for bug_file in outputs_dir.glob("Agent-*-bugs.yaml"):
        try:
            with open(bug_file, encoding='utf-8') as f:
                agent_bugs = yaml.safe_load(f)
                if agent_bugs:
                    for bug in agent_bugs:
                        bug['source_agent'] = bug_file.stem.replace('-bugs', '')
                    bugs.extend(agent_bugs)
        except Exception as e:
            print(f"WARNING: 无法读取 {bug_file}: {e}")
    return bugs

def deduplicate_bugs(bugs: list[dict]) -> tuple[list[dict], int]:
    """
    去重策略：
    1. 按 (file, line//10) 分组
    2. 合并同根因Bug
    3. 保留严重度最高的
    """
    groups = defaultdict(list)
    for bug in bugs:
        file = bug.get('file', 'unknown')
        line = bug.get('line', 0)
        key = (file, line // 10)
        groups[key].append(bug)

    deduped = []
    dup_count = 0
    for key, group in groups.items():
        if len(group) == 1:
            deduped.append(group[0])
        else:
            dup_count += len(group) - 1
            # 保留严重度最高的（P0 > P1 > P2）
            severity_order = {'P0': 0, 'P1': 1, 'P2': 2}
            best = min(group, key=lambda b: severity_order.get(b.get('severity', 'P2'), 2))
            best['merged_from'] = len(group)
            deduped.append(best)

    return sorted(deduped, key=lambda b: {'P0': 0, 'P1': 1, 'P2': 2}.get(b.get('severity', 'P2'), 2)), dup_count

def score_chain(chain: dict) -> float:
    """5维评分"""
    impact = chain.get('impact_score', 5) * 0.40
    breadth = chain.get('breadth', 1) * 0.20
    coverage = chain.get('coverage', 1) * 0.20
    executable = (1 if chain.get('executable', False) else 0.3) * 0.10
    novelty = chain.get('novelty', 5) * 0.10
    return impact + breadth + coverage + executable + novelty

def main():
    outputs_dir = Path('outputs')
    if not outputs_dir.exists():
        print("ERROR: outputs/ 目录不存在")
        sys.exit(1)

    # Bug去重
    bugs = load_bug_files(outputs_dir)
    print(f"加载 {len(bugs)} 个Bug")
    deduped, dup_count = deduplicate_bugs(bugs)
    print(f"去重后: {len(deduped)} 个Bug，移除 {dup_count} 个重复")

    # 写入MULTI_AGENT_BUGS.md
    with open('MULTI_AGENT_BUGS.md', 'w', encoding='utf-8') as f:
        f.write(f"# 去重Bug清单\n\n> 共 {len(deduped)} 个Bug（去除 {dup_count} 个重复）\n\n")
        for bug in deduped:
            f.write(f"## {bug.get('file', '?')}:{bug.get('line', '?')} — {bug.get('severity', 'P2')}\n")
            f.write(f"- 影响: {bug.get('impact', 'N/A')}\n")
            f.write(f"- 根因: {bug.get('root_cause', 'N/A')}\n")
            f.write(f"- 修复: {bug.get('fix', 'N/A')}\n\n")

    # TODO: 链合成逻辑
    print("完成: MULTI_AGENT_BUGS.md")

if __name__ == '__main__':
    main()
