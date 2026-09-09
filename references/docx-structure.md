# Optional Chinese DOCX Report

Generate a DOCX only when the user asks for one. The engineering program remains valid without a DOCX,
and report generation must not block source verification.

## Inputs

Use verified local Markdown/JSON evidence: goal, architecture map, task graph, findings, changes,
checks, fixed hashes, limitations, and next actions. Do not scrape private conversation history or
include credentials, tokens, cookies, raw private media, hidden reasoning, or unrelated absolute
paths.

## Adaptive Structure

Include only sections supported by evidence:

1. 执行摘要
2. 范围、非目标与冻结边界
3. 架构与依赖关系
4. 任务与所有权
5. Findings / changes
6. Test and verification results
7. Failed or superseded evidence
8. Remaining risks and next actions
9. Artifact index with hashes

Do not force a fixed number of architecture groups, findings, chains, weeks, or charts.

## Generation

Use an already available document runtime or the workspace's bundled document dependencies. Do not
install packages automatically. Write a new output filename and never overwrite a prior signed
report. Keep diagrams and styles offline; do not load CDN scripts, upload content, or use remote
tracking assets.

After generation, verify that the file exists, opens as a valid OOXML ZIP, contains the requested
sections, and has no unexpected external relationships. Record its physical SHA-256 and cite the
source evidence. If DOCX generation is unavailable, produce a local Markdown report and state that
DOCX was not generated.

