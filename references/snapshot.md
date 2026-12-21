# One-wave planner

From the Skill root run `python -B scripts/plan_wave.py -` with one UTF-8 JSON object on stdin,
or replace the dash with a snapshot file. Requires Python 3.10+. Use in-memory input by default.
Keep any authorized checkpoints outside the Skill. The program only reads that input and prints
JSON. It has no access to worker state, repository evidence or actual locks. A proposal grants
no permissions. Do not run it twice against unchanged state and dispatch both results.

## Snapshot fields

Supply exactly `worker_limit` and `tasks`. Use the smaller of the authorized worker cap and
the number of workers the host can support for this job, including existing active workers but
excluding the controller. Set zero for a reconciliation-only pass or exhausted budget.

Each task object requires the following fields.

| Field | Meaning |
|---|---|
| id, goal | Unique stable task ID and a self-contained goal, both nonempty strings |
| revision | Current fingerprint of relevant source bytes, dirty changes, task contract and consumed outputs. Recompute before planning and after integration. Preserve the actual previous receipt. |
| state | queued, running, unknown, failed, returned or integrated |
| attempt | Integer 0 for queued work, otherwise the most recent assignment number starting at 1 |
| checks | Nonempty list of unique required check IDs. Map these to permitted acceptance commands before sending. |

Optional fields are omitted when inapplicable. Lists contain distinct nonempty strings.

- `needs` lists predecessor IDs. Only accepted predecessors unlock consumers. Supply immutable,
  verified external inputs through `inputs` as authorized versioned pointers.
- `owns` lists writable paths. An empty or absent list means read-only. Writers require a unique
  `worktree` path relative to the common workspace. `reads` lists live reads, excluding immutable
  snapshots. `forbidden` lists protected paths. Use literal canonical relative paths with exact
  casing. Resolve symlinks, aliases and generated paths first. Conflicts ignore case conservatively.
- `resources` lists exclusive host resource IDs, including ports, database namespaces and caches.
  Use identical IDs for the same resource across tasks. Omission declares no such reservations.
- `effect` defaults to none for local work. For external writes, enter unknown **before** an
  operation may start. After inspecting the destination use confirmed if already applied or absent
  if safely ruled out. Never infer absence from a timeout.
- For a failed attempt, set `stopped` true only after confirming termination and inspecting partial
  changes. A retry additionally requires `transient` true, a nonempty `new_evidence` description
  and `max_attempts` above the current number. Default maximum is one including the first try.
  An unchanged diagnosis, missing permission or ambiguous effect must stay blocked.
- For returned or integrated work, `receipt` contains the original id, attempt, revision, actual
  `changed` paths, `passed` and `failed` check ID lists, and an `evidence` pointer. Reconstruct
  these from the actual diff and check outputs. Retain prior attempts separately. A writer needs a
  nonempty in-scope diff. Handle already-satisfied goals by a separate read-only verification.
  Only the controller sets `verified` true after inspecting evidence, checking independent review
  requirements and verifying integration against current inputs.

## Applying decisions

1. Check for exit 2 (invalid snapshot, cycle or conflicting live reservations). Correct the
   snapshot from observed facts before proceeding. Exit 0 means planning succeeded even if all
   tasks are blocked. Only `accepted` counts toward progress. `review` requires controller checks.
2. Keep unknown or possibly running owners reserved. Investigate `reconcile`, stale receipts,
   scope errors and check mismatches. Recheck affected descendants on `revalidate`. Independently
   reconcile any external effect. Do not resend a confirmed operation.
3. For each proposed packet, recheck host capacity, authority and resource ownership. Resolve
   conflicts serially. Only the controller may reserve resources and mark the assignment running
   with the proposed attempt and revision before launch. If launch is uncertain, mark unknown.
   Send only that packet plus the [worker contract](agent-prompt-template.md). Never pass the
   controller snapshot. Record the disposition of every proposal before planning again.
4. On a return, compare actual output against the original assignment. Store a failed result as
   failed, a successful submission as returned. Integrate only after the [unit gate](verification-protocol.md).
   Rebuild the snapshot on resume from live observations. Rerun after each material change.
