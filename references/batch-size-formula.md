# Parallel Capacity And Isolation

Choose fan-out from the actual execution environment, not CPU count.

## Capacity Rule

```text
fan_out = min(
  user_requested_limit,
  available_agent_slots_after_controller,
  dependency_ready_tasks,
  isolated_worktrees_and_runtime_allocations
)
```

Omit an unspecified user limit. Keep one controller slot. A value of one means serialize. Never
create work merely to fill capacity.

CPU cores can inform local test concurrency, but they do not create agent slots, worktrees, memory,
ports, database namespaces, credentials, or integration capacity.

## Readiness Gate

A task is dependency-ready only when:

- all declared predecessors are integrated or immutable inputs;
- its owned and forbidden paths are disjoint from other writers;
- it has an independent worktree and unique task/thread identity;
- ports, databases, caches, browser profiles, temp roots, and external prefixes do not collide;
- its acceptance commands and completion schema are explicit.

Same-directory helpers may run concurrently only when all are read-only. If any writer cannot be
isolated, serialize writers.

## Recovery

Retry only when new evidence indicates a transient failure. Do not use a fixed wall-clock timeout as
proof that a worker failed. Record the exact failed operation, preserve partial evidence, and stop the
affected dependency branch after repeated failure without a new hypothesis. Other independent
branches may continue if their inputs remain valid.

The controller, not a worker, decides replacement, integration, and progress totals.

