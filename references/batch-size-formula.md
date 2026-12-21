# Parallel Capacity And Isolation

Choose fan-out from the actual execution environment, not CPU count.

## Capacity Rule

```text
fan_out = min(
  remaining_user_concurrency_allowance,
  available_agent_slots_after_controller,
  dependency_ready_tasks,
  compatible_new_assignments
)
```

Compute additional starts. Subtract active workers from any user concurrency cap, floor at zero,
and omit an unspecified cap. Count only free worker slots after reserving the controller slot once.
One free slot permits one more start. Stop new starts when the authorized budget is exhausted.

CPU cores can inform local test concurrency, but they do not create agent slots, worktrees, memory,
ports, database namespaces, credentials, or integration capacity.

## Readiness Gate

A task is dependency-ready only when:

- all declared predecessors are integrated or immutable inputs;
- its writes stay within its own allowed paths and outside its forbidden paths;
- each writer has an independent worktree and every assignment has a unique identity;
- ports, databases, caches, browser profiles, temp roots, and external prefixes do not collide;
- its acceptance commands and completion schema are explicit.

Resolve paths relative to the integration root, accounting for directory ancestry, aliases and
filesystem case rules. Include generated files. Reject concurrent write/write overlap and live
read/write overlap. Shared forbidden paths and immutable reads are safe. Same-directory helpers
may run concurrently only when all are read-only. If isolation fails, the controller writes serially.

Build a compatible set incrementally. Check each candidate against active reservations and those
already selected in this pass. Reserve before starting. With two slots, if A and B both need
port 7000 and C reads a fixed snapshot, start A and C. Reconsider B on release. If D consumes
A's output, D waits for the accepted input even if A reports success early.

## Recovery

1. On resume, reconcile the last accepted output with the live owner, worktree changes, input
   revision and observed side effects. Differentiate an unknown owner from a stopped owner.
2. If the owner may still be writing, retain the reservation. Inspect partial work after it stops.
   For an uncertain external effect, check its destination or receipt before any repeat. Leave
   that operation blocked if the outcome cannot be established.
3. Separate transient failures from missing permissions, invalid contracts and integration defects.
   Resolve the cause before assigning corrected work. Bound retries by the remaining budget and
   a stated stop condition. Never relay an unchanged blocker back around the same chain of owners.
4. Give replacement work a new attempt ID. Preserve prior evidence. When an input changes, recheck
   affected consumers and their dependent results before reuse. Keep unrelated accepted results.

Retry only when new evidence indicates a transient failure. Do not use a fixed wall-clock timeout as
proof that a worker failed. Record the exact failed operation, preserve partial evidence, and stop the
affected dependency branch after repeated failure without a new hypothesis. Other independent
branches may continue if their inputs remain valid.

The controller, not a worker, decides replacement, integration, and progress totals.

