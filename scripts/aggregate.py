#!/usr/bin/env python3
"""
aggregate.py — Bug去重+链合成引擎
Phase 5: 收集所有Agent输出→去重→聚合→写入MULTI_AGENT_BUGS.md和MULTI_AGENT_CHAINS.md

版本: v1.0.2 | 来源: multi-agent-shiniyaya
"""

import sys
import json
import yaml
from pathlib import Path
from collections import defaultdict
from datetime import datetime

def load_bug_files(outputs_dir: Path) -> list[dict]:
    """加载所有Agent的bugs.yaml/bugs.json文件"""
    bugs = []
    for bug_file in sorted(outputs_dir.glob("Agent-*-bugs.*")):
        try:
            suffix = bug_file.suffix
            with open(bug_file, encoding='utf-8') as f:
                if suffix in ('.yaml', '.yml'):
                    agent_bugs = yaml.safe_load(f) or []
                elif suffix == '.json':
                    agent_bugs = json.load(f) or []
                else:
                    print(f"WARNING: 未知格式 {bug_file}")
                    continue
            if agent_bugs:
                if isinstance(agent_bugs, dict):
                    agent_bugs = [agent_bugs]
                for bug in agent_bugs:
                    bug['source_agent'] = bug_file.stem.replace('-bugs', '')
                bugs.extend(agent_bugs)
        except Exception as e:
            print(f"WARNING: 无法读取 {bug_file}: {e}")
    return bugs

def load_chain_files(outputs_dir: Path) -> list[dict]:
    """加载所有Agent输出中的交叉利用链"""
    chains = []
    for output_file in sorted(outputs_dir.glob("Agent-*-output.md")):
        try:
            content = output_file.read_text(encoding='utf-8')
            # 从Markdown中提取第5节（交叉利用链分析）
            in_section5 = False
            current_chain = None
            for line in content.split('\n'):
                if '第 5 节' in line or '交叉利用链' in line:
                    in_section5 = True
                    continue
                if in_section5 and line.startswith('### 链 '):
                    if current_chain:
                        chains.append(current_chain)
                    current_chain = {
                        'title': line.replace('### 链 ', '').strip(),
                        'source_agent': output_file.stem.replace('-output', ''),
                        'raw': line
                    }
                elif in_section5 and current_chain and line.startswith('|'):
                    parts = [p.strip() for p in line.split('|') if p.strip()]
                    if len(parts) >= 2:
                        key = parts[0].lower()
                        val = parts[1]
                        if '标题' in key:
                            current_chain['title'] = val
                        elif '影响' in key:
                            val_lower = val.lower()
                            if 'high' in val_lower:
                                current_chain['impact_score'] = 9
                            elif 'medium' in val_lower:
                                current_chain['impact_score'] = 5
                            else:
                                current_chain['impact_score'] = 2
                        elif '涉及层' in key:
                            current_chain['layers'] = val
                            current_chain['breadth'] = len(val.split('→'))
                        elif 'skill' in key:
                            current_chain['skills'] = val.split('→')
                            current_chain['coverage'] = len(current_chain['skills'])
                        elif '直接可执行' in key or 'executable' in key.lower():
                            current_chain['executable'] = 'yes' in val.lower() or '是' in val.lower()
                elif in_section5 and (line.startswith('## ') or line.startswith('# ')):
                    if current_chain:
                        chains.append(current_chain)
                        current_chain = None
                    in_section5 = False
            if current_chain:
                chains.append(current_chain)
        except Exception as e:
            print(f"WARNING: 无法解析 {output_file}: {e}")
    return chains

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
    severity_order = {'P0': 0, 'P1': 1, 'P2': 2}
    for key, group in groups.items():
        if len(group) == 1:
            deduped.append(group[0])
        else:
            dup_count += len(group) - 1
            best = min(group, key=lambda b: severity_order.get(
                str(b.get('severity', 'P2')).upper(), 2))
            best['merged_from'] = len(group)
            deduped.append(best)

    return (sorted(deduped, key=lambda b: severity_order.get(
        str(b.get('severity', 'P2')).upper(), 2)), dup_count)

def score_chain(chain: dict) -> float:
    """5维评分：影响40% + 广度20% + 覆盖20% + 可执行10% + 新颖10%"""
    impact = chain.get('impact_score', 5) * 0.40
    breadth = min(chain.get('breadth', 1), 5) * 0.20
    coverage = min(chain.get('coverage', 1), 5) * 0.20
    executable = (1.0 if chain.get('executable', False) else 0.3) * 0.10
    novelty = chain.get('novelty', 5.0) * 0.10
    return round(impact + breadth + coverage + executable + novelty, 1)

def synthesize_chains(chains: list[dict], top_n: int = 20) -> list[dict]:
    """链合成：去重 → 5维评分 → 选取TOP N"""
    seen_titles = set()
    unique_chains = []
    for chain in chains:
        key = chain.get('title', '').strip().lower()[:50]
        if key and key not in seen_titles:
            seen_titles.add(key)
            chain['total_score'] = score_chain(chain)
            unique_chains.append(chain)

    unique_chains.sort(key=lambda c: c.get('total_score', 0), reverse=True)
    return unique_chains[:top_n]

def main():
    outputs_dir = Path('outputs')
    if not outputs_dir.exists():
        print("ERROR: outputs/ 目录不存在")
        sys.exit(1)

    # Bug去重
    bugs = load_bug_files(outputs_dir)
    print(f"加载 {len(bugs)} 个Bug (来自 {len(set(b.get('source_agent','?') for b in bugs))} 个Agent)")
    deduped, dup_count = deduplicate_bugs(bugs)
    print(f"去重后: {len(deduped)} 个Bug，移除 {dup_count} 个重复 (去重率 {dup_count/max(1,len(bugs))*100:.0f}%)")

    # Bug严重度统计
    severity_counts = defaultdict(int)
    for bug in deduped:
        sev = str(bug.get('severity', 'P2')).upper()
        severity_counts[sev] += 1
    print(f"  P0: {severity_counts.get('P0', 0)}, P1: {severity_counts.get('P1', 0)}, P2: {severity_counts.get('P2', 0)}")

    # 写入MULTI_AGENT_BUGS.md
    with open('MULTI_AGENT_BUGS.md', 'w', encoding='utf-8') as f:
        f.write(f"# 去重Bug清单\n\n")
        f.write(f"> 生成时间: {datetime.now().isoformat()}\n")
        f.write(f"> 共 {len(deduped)} 个Bug（去除 {dup_count} 个重复）\n")
        f.write(f"> 严重度分布: P0={severity_counts.get('P0',0)}, P1={severity_counts.get('P1',0)}, P2={severity_counts.get('P2',0)}\n\n")
        for i, bug in enumerate(deduped, 1):
            sev = bug.get('severity', 'P2')
            f.write(f"## Bug {i}: {bug.get('file', '?')}:{bug.get('line', '?')} — {sev}\n")
            f.write(f"- **影响**: {bug.get('impact', 'N/A')}\n")
            f.write(f"- **根因**: {bug.get('root_cause', 'N/A')}\n")
            f.write(f"- **修复**: {bug.get('fix', 'N/A')}\n")
            if bug.get('merged_from'):
                f.write(f"- **来源**: 合并自 {bug['merged_from']} 个Agent的重复报告\n")
            f.write(f"- **源Agent**: {bug.get('source_agent', '?')}\n\n")
    print("完成: MULTI_AGENT_BUGS.md")

    # 链合成
    chains = load_chain_files(outputs_dir)
    print(f"\n加载 {len(chains)} 条交叉利用链 (来自 {len(set(c.get('source_agent','?') for c in chains))} 个Agent)")
    top_chains = synthesize_chains(chains, top_n=20)
    print(f"合成后: TOP {len(top_chains)} 条链")

    # 写入MULTI_AGENT_CHAINS.md
    with open('MULTI_AGENT_CHAINS.md', 'w', encoding='utf-8') as f:
        f.write(f"# TOP {len(top_chains)} 交叉利用链\n\n")
        f.write(f"> 生成时间: {datetime.now().isoformat()}\n")
        f.write(f"> 5维评分: 影响(40%) + 广度(20%) + 覆盖(20%) + 可执行(10%) + 新颖(10%)\n\n")
        for i, chain in enumerate(top_chains, 1):
            f.write(f"## 链 {i}: {chain.get('title', '未命名')}\n\n")
            f.write(f"| 属性 | 值 |\n")
            f.write(f"|------|-----|\n")
            f.write(f"| 总分 | {chain.get('total_score', 0)} |\n")
            f.write(f"| 涉及层 | {chain.get('layers', '?')} |\n")
            f.write(f"| Skill链 | {chain.get('skills', '?')} |\n")
            f.write(f"| 可执行 | {'Yes' if chain.get('executable') else 'No'} |\n")
            f.write(f"| 源Agent | {chain.get('source_agent', '?')} |\n\n")
    print("完成: MULTI_AGENT_CHAINS.md")

if __name__ == '__main__':
    main()
