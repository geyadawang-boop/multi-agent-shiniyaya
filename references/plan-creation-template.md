# Task Graph Plan Contract

Use a task graph only for work that benefits from separate ownership or dependency-aware integration.
A small sequential edit does not require GROUPS, FLEET, or one task per action.

## Plan Header

```markdown
# <program name>

- Goal:
- Non-goals:
- Target:
- Baseline evidence:
- Protected paths/artifacts:
- Public contracts:
- External/production boundaries:
- Target checks:
- Full check:
```

Attach the current architecture slice: modules, functions, callers, dependents, shared state, tests,
negative invariants, dynamic/unresolved edges, and the impact rows that justify the plan.

## Task Record

```yaml
id:
attempt_id:
input_revision:
goal:
mode: read-only | writer
owns: []
forbidden_paths: []
depends_on: []
consumes: []
produces: []
runtime:
  worktree:
  port:
  database:
  cache:
acceptance: []
rollback:
status: planned | running | blocked | completed | integrated
thread_id:
commit_or_diff:
```

Omit unused runtime fields. A writer must own every path it can change; shared files belong to the
controller/integrator and are forbidden to workers. A read-only task has an empty `owns` list for
writes.

## Planning Rules

1. Derive tasks from causal impact rows, not an arbitrary architecture taxonomy or desired agent
   count.
2. Split when outputs can be reviewed independently; merge when splitting would expose the same
   mutable state or require duplicate context.
3. Declare exact consumed and produced public contracts when one task feeds another.
4. Keep behavior-preserving refactors, features, dependency upgrades, and schema changes separable.
5. Give each task an observable acceptance command and rollback path.
6. Detect cycles, path overlap, shared runtime resources, and an invalid predecessor before dispatch.
7. Use an independent worktree for each concurrent writer. Serialize when isolation is unavailable.
8. Do not require commits or external tracker entries unless the user requested them.
9. Do not pause for routine approval after the user authorized execution. Pause only for a material
   decision, destructive/external effect, credentials, cost, or production authority.

## Scheduling

Bind the input revision to the actual inputs, including relevant uncommitted changes. A branch
name alone cannot identify them. For retries, record the previous attempt, reason, evidence of
release and stop condition. Use the [readiness gate](batch-size-formula.md) after each return.
Keep the records in the controller's working context unless persistent artifacts are requested.

## Integration Order

Topologically order tasks, integrate one unit at a time, and run its dependent checks before the next
unit. The controller alone updates the plan status and shared evidence. A task is `completed` after
its acceptance passes and `integrated` only after controller verification.

