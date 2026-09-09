---
name: multi-agent-shiniyaya
description: "用于用户明确要求多 Agent（或 workers/bots/runners 等同义称呼）、多个 Codex tasks/worktrees 或 parallel reviewers 进行并行开发、全量代码审计、所有 Skill/跨 Skill 协同，以及活动多 Agent 项目的 GROUPS/FLEET/report/handoff。Use when the user explicitly requests multiple agents (or synonyms such as workers, bots, runners), parallel reviewers, or Codex tasks/worktrees for implementation, a full audit, coordinated all-Skill work, or artifacts for an active multi-agent program. Do not use for ordinary continue/status, single-file work, one-Skill edits, simple DOCX conversion, or conceptual, quoted, hypothetical, or negated multi-agent requests."
---

# Multi-Agent Shiniyaya

Coordinate complex engineering work without turning ordinary tasks into orchestration ceremony.
Keep one controller responsible for scope, ownership, integration, evidence, and status.

## Intake

1. Apply the latest user instruction first. A request to continue without waiting removes routine
   checkpoints but does not expand authority.
2. Reject implicit invocation for quoted, hypothetical, explanatory, or negated multi-agent text.
3. Confirm that the request needs a full parallel audit, explicit parallel implementation,
   coordinated all-Skill improvement, or artifacts belonging to an active multi-agent program.
4. Select exactly one route from [execution-routes.md](references/execution-routes.md).
5. If no route matches, leave this Skill and use the narrower neighboring workflow.

## Non-Negotiable Rules

- Read repository instructions, current state, architecture, tests, and user-owned changes before
  planning writes. Never reset, clean, stash, overwrite, or absorb unrelated work.
- Use [architecture-first-change-control.md](references/architecture-first-change-control.md) before
  a cross-module edit, full-codebase audit, substantial refactor, or multi-Skill program.
- Do not spawn or dispatch workers unless the user explicitly requested multiple agents, parallel
  tasks, worktrees, or equivalent delegation.
- Concurrent writers require independent worktrees, disjoint path ownership, and isolated runtime
  resources. Serialize writers when isolation is unavailable. Same-directory helpers are read-only.
- Keep the controller as the sole owner of task manifests, shared artifacts, integration, progress,
  and final reporting.
- Change real target files only within the authorized scope. Distinguish `Applied`,
  `Partially Applied`, and `Requires Manual`; never present a report as an implementation.
- Use observable evidence: source bytes, public interfaces, diffs, tests, receipts, logs, and fixed
  hashes. Never request, persist, or score hidden chain-of-thought.
- Preserve failed evidence and immutable predecessors. Use a new filename for a new candidate or
  closeout.
- Ask only when a missing decision changes scope, public behavior, destructive/external state,
  credentials, cost, or production authority. Otherwise make a bounded assumption and continue.

## Workflow

### 1. Discover

Identify the target, explicit goal, protected paths, repository/worktree state, available agent slots,
test commands, external boundaries, and unavailable capabilities. Record assumptions and non-goals.

### 2. Establish The Architecture And Change Contract

Build or refresh the affected architecture slice. Map modules, functions, callers, dependents,
shared state, contracts, tests, and intentionally absent edges. Produce causal impact rows and run the
smallest reproducer before editing.

### 3. Build The Task Graph

For explicit parallel work, define tasks with goals, owned and forbidden paths, dependencies,
runtime allocations, acceptance commands, and completion records. Use the smallest useful fan-out;
actual tool capacity overrides historical CPU formulas.

Use [agent-prompt-template.md](references/agent-prompt-template.md) only for complex workers. Keep raw
artifacts and expected checks in prompts; do not leak the intended review conclusion.

### 4. Execute And Integrate

Run independent tasks in dependency order. Validate each unit before integration, then run the
narrowest affected checks. Stop on undeclared overlap, invalid task state, an unexplained critical
failure, or a public contract change outside scope.

### 5. Evaluate

After integration, refresh impact evidence and run architecture/contract checks plus the full suite.
For Skill work, create dev and frozen held-out cases before edits, follow official skill-creator
structure, run official validation, and forward-test without leaking expected decisions.

Use [verification-protocol.md](references/verification-protocol.md) for aggregation and
[skill-upgrade-protocol.md](references/skill-upgrade-protocol.md) for an established Skill evaluation
loop. Networked or paid optimization requires explicit model and budget approval.

### 6. Report And Hand Off

Report unit and overall progress from completed gates, include an ETA range, distinguish verified
facts from assumptions, and list tests not run. Create a new resumable handoff with exact paths and
hashes only when the user requested one or an active program already requires one. Send each
completed unit to the user-designated independent review task when one exists.

## Optional Route Resources

- Plan/task graph: [plan-creation-template.md](references/plan-creation-template.md)
- Capacity history: [batch-size-formula.md](references/batch-size-formula.md)
- Chinese DOCX report: [docx-structure.md](references/docx-structure.md)
- Skill routing cases: [routing-evaluation-cases.jsonl](references/routing-evaluation-cases.jsonl)
- Frozen held-out routing cases: [routing-held-out-cases.v1.jsonl](references/routing-held-out-cases.v1.jsonl)
- Skill evaluation history: [results.tsv](references/results.tsv)
- Contract validator: [validate_skill_contract.py](scripts/validate_skill_contract.py)
- Validator tests: [test_validate_skill_contract.py](scripts/test_validate_skill_contract.py)

Load only the resource required by the selected route. Do not run installers, create Git history,
write external trackers, persist credentials, or publish artifacts unless the user explicitly asks
and the relevant authority gate is satisfied.
