#!/usr/bin/env python3
"""
progress-dashboard.py — MEMORY.md进度仪表板
每批完成后更新MEMORY.md中的进度信息

版本: v1.0.2 | 来源: multi-agent-shiniyaya
"""

import os
import re
from pathlib import Path
from datetime import datetime


def read_memory(memory_path: str) -> str:
    """读取MEMORY.md内容"""
    if os.path.exists(memory_path):
        return Path(memory_path).read_text(encoding='utf-8')
    return ''

def write_memory(memory_path: str, content: str):
    """写入MEMORY.md"""
    Path(memory_path).parent.mkdir(parents=True, exist_ok=True)
    Path(memory_path).write_text(content, encoding='utf-8')

def extract_meta(memory_content: str) -> dict:
    """从MEMORY.md中提取已有元数据"""
    meta = {}
    for line in memory_content.split('\n'):
        m = re.match(r'^- (\w+): (\d+)', line)
        if m:
            meta[m.group(1)] = int(m.group(2))
    return meta

def generate_dashboard(batch: int, total_batches: int,
                       agents_done: int, total_agents: int,
                       bugs_found: int, chains_found: int,
                       phase: str = '',
                       status: str = 'running',
                       version: str = 'v1.0.2') -> str:
    """生成进度仪表板Markdown块"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    progress_pct = f'{agents_done/max(1, total_agents)*100:.0f}%' if total_agents > 0 else 'N/A'
    batch_pct = f'{batch/max(1, total_batches)*100:.0f}%' if total_batches > 0 else 'N/A'

    status_emoji = {
        'running': '🔄',
        'paused': '⏸️',
        'completed': '✅',
        'failed': '❌',
    }.get(status, '🔄')

    return f"""## 进度仪表板 {status_emoji}

| 指标 | 值 |
|------|-----|
| 当前批次 | {batch}/{total_batches} ({batch_pct}) |
| 已完成Agent | {agents_done}/{total_agents} ({progress_pct}) |
| 发现Bug | {bugs_found} |
| 交叉利用链 | {chains_found} |
| 当前阶段 | {phase or '—'} |
| 状态 | {status_emoji} {status} |
| 最后更新 | {timestamp} |
| Skill版本 | {version} |

"""

def update_progress(memory_path: str = 'MEMORY.md',
                    batch: int = 1,
                    total_batches: int = 1,
                    agents_done: int = 0,
                    total_agents: int = 0,
                    bugs_found: int = 0,
                    chains_found: int = 0,
                    phase: str = '',
                    status: str = 'running',
                    version: str = 'v1.0.2',
                    dry_run: bool = False):
    """更新MEMORY.md中的进度仪表板

    策略：
    - 如果MEMORY.md已存在，替换其中的"## 进度仪表板"块
    - 如果不存在，创建新文件并写入仪表板
    - 仪表板前后的内容保持不变
    """
    content = read_memory(memory_path)

    dashboard = generate_dashboard(
        batch=batch, total_batches=total_batches,
        agents_done=agents_done, total_agents=total_agents,
        bugs_found=bugs_found, chains_found=chains_found,
        phase=phase, status=status, version=version,
    )

    if dry_run:
        print(dashboard)
        return

    # Replace existing dashboard or append
    if '## 进度仪表板' in content:
        # 替换已有的仪表板块（到下一个 ## 标题或文件末尾）
        start = content.index('## 进度仪表板')
        rest = content[start:]
        # 找到下一个 ## 标题（跳过当前行）
        next_section = rest.find('\n## ', len('## 进度仪表板'))
        if next_section > 0:
            end = start + next_section
            new_content = content[:start] + dashboard + content[end:]
        else:
            new_content = content[:start] + dashboard
    else:
        # 追加到文件末尾
        new_content = content.rstrip() + '\n\n' + dashboard

    write_memory(memory_path, new_content)
    print(f"进度仪表板已更新: 批次{batch}/{total_batches}, Agent{agents_done}/{total_agents}, "
          f"Bug{bugs_found}, 链{chains_found} [{status}]")

def read_progress(memory_path: str = 'MEMORY.md') -> dict:
    """只读方式获取当前进度（不修改文件）"""
    content = read_memory(memory_path)
    if '## 进度仪表板' not in content:
        return {'error': '进度仪表板不存在'}
    # 从仪表板表提取值
    result = {}
    table_section = content.split('## 进度仪表板')[1].split('\n## ')[0] if '\n## ' in content.split('## 进度仪表板')[1] else content.split('## 进度仪表板')[1]
    for line in table_section.split('\n'):
        m = re.match(r'\| (.+) \| (.+) \|', line)
        if m:
            key = m.group(1).strip()
            val = m.group(2).strip()
            result[key] = val
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='更新MEMORY.md进度仪表板')
    parser.add_argument('--memory', default='MEMORY.md', help='MEMORY.md文件路径')
    parser.add_argument('--batch', type=int, default=1, help='当前批次号')
    parser.add_argument('--total', type=int, default=1, help='总批次数')
    parser.add_argument('--done', type=int, default=0, help='已完成Agent数')
    parser.add_argument('--agents', type=int, default=0, help='总Agent数')
    parser.add_argument('--bugs', type=int, default=0, help='发现Bug数')
    parser.add_argument('--chains', type=int, default=0, help='交叉利用链数')
    parser.add_argument('--phase', default='', help='当前阶段名称')
    parser.add_argument('--status', default='running',
                        choices=['running', 'paused', 'completed', 'failed'],
                        help='当前状态')
    parser.add_argument('--version', default='v1.0.2', help='Skill版本')
    parser.add_argument('--read', action='store_true', help='只读当前进度（不修改文件）')
    parser.add_argument('--dry-run', action='store_true', help='打印仪表板而不写入文件')
    args = parser.parse_args()

    if args.read:
        progress = read_progress(args.memory)
        for k, v in progress.items():
            print(f'{k}: {v}')
    else:
        update_progress(
            memory_path=args.memory,
            batch=args.batch,
            total_batches=args.total,
            agents_done=args.done,
            total_agents=args.agents,
            bugs_found=args.bugs,
            chains_found=args.chains,
            phase=args.phase,
            status=args.status,
            version=args.version,
            dry_run=args.dry_run,
        )
