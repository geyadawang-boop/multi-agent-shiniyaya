# Execution Routes

Select one primary route after intake. Architecture-first change control is a shared prerequisite for
complex routes, not a fifth route.

## Route Matrix

| Route | Entry | Actions | Exit |
|---|---|---|---|
| `read-only-audit` | The user requests a full repository/Skill audit, usually with parallel reviewers | Freeze a source point, map architecture, partition independent review axes, reproduce findings, deduplicate by root cause | Severity-ordered findings with evidence and unrun checks; no target/source writes |
| `parallel-execution` | The user explicitly requests multiple agents, Codex tasks, worktrees, or parallel implementation | Build a dependency DAG, allocate non-overlapping paths and runtime resources, dispatch isolated writers, integrate in order | Integrated changes pass target and full gates |
| `skill-program` | The user requests cross-Skill/all-Skill development or a coordinated Skill upgrade | Create dev and held-out cases before edits, follow official skill-creator structure, update one candidate, validate and forward-test | Trigger, route, execution, and held-out gates pass |
| `artifact-management` | GROUPS/FLEET/plan/report/handoff work is part of an active multi-agent program | Update the controller-owned artifact using fresh evidence and a new filename when immutable | Artifact validates and points to exact current evidence |

When a request combines a full audit with explicit repair, fix, remediation, or implementation,
select `parallel-execution`: the audit is its discovery phase, and the requested writes require the
writer-isolation and integration contract. Select `read-only-audit` only when the requested outcome
is findings/evidence without source modification.

Ordinary status questions, “continue” messages, single-file fixes, conceptual questions, simple DOCX
conversion, quoted/hypothetical phrases, negated multi-agent requests, and one-Skill edits belong to
neighboring workflows and do not invoke this Skill.

`read-only-audit` workers return findings through their completion records and never write files. If
the user explicitly requests a new report or handoff alongside the audit, only the controller may
create that new artifact after findings are verified; this does not authorize target/source edits or
overwriting an existing artifact. A report or handoff request by itself belongs to
`artifact-management` only when it is part of an already active multi-agent program.

## Controller Contract

The controller is the **sole orchestration owner**. It owns the task graph, shared artifacts,
integration order, progress totals, stop decisions, and final report. A worker owns only its declared
paths and must not edit controller artifacts.

The latest user instruction controls continuation. A request such as “continue without waiting”
removes routine checkpoints; it does not authorize destructive cleanup, credentials, paid/networked
evaluation, production mutation, or external messages. Pause only for a material missing decision or
an explicit safety/authority gate.

## Isolation Contract

- Concurrent writers use an **independent worktree**, unique task/thread identity, and unique runtime
  resources. Do not infer capacity from CPU count alone; use the actual available agent slots and the
  smallest useful fan-out.
- Same-directory helpers are read-only. If worktrees are unavailable, serialize writers.
- Every path has one writer. Shared files belong to the controller/integrator.
- Give each task the minimum architecture slice, public contract, protected paths, acceptance command,
  and completion schema needed to work independently.
- Do not send hidden reasoning or expected review answers. Send raw artifacts and observable checks.

Use [agent-prompt-template.md](agent-prompt-template.md) for a complex worker prompt and
[batch-size-formula.md](batch-size-formula.md) for readiness, reservations and recovery. Actual
tool capacity bounds dispatch. A zero slot count means no new workers.

## Integration And Verification

1. Validate a task result before integration.
2. Integrate dependencies before dependents.
3. Run the narrowest relevant test after each unit.
4. Run architecture/contract checks after dependency changes.
5. Run the full suite once at the final candidate.
6. Preserve failed logs; never overwrite them with a later pass.
7. Send each completed unit to the user-designated independent review task when one exists.

Use [verification-protocol.md](verification-protocol.md) for aggregation checks. Use
[skill-upgrade-protocol.md](skill-upgrade-protocol.md) only for a Skill candidate with stable cases;
do not invoke networked model optimization without explicit model and budget authority.

## Artifact And Progress Contract

Report both branch/unit progress and overall progress from completed acceptance gates, not elapsed
time. Give ETA as a range and identify external prerequisites separately. For resumable state, create
a new handoff rather than rewriting an older closeout.

Load these only when requested by the route:

- Planning: [plan-creation-template.md](plan-creation-template.md)
- DOCX report: [docx-structure.md](docx-structure.md)
- Dispatch and recovery decisions: [snapshot.md](snapshot.md)
