# Architecture-First Change Control

Use this reference before a cross-module implementation, full-codebase audit, substantial refactor,
or multi-Skill improvement program. Skip it for a genuinely isolated edit whose callers, state, and
test surface are already known.

## 1. Read Before Proposing

Read repository instructions, architecture documents, manifests, public contracts, tests, and the
actual code on the target path. Record unavailable inputs rather than inventing them. Prefer an
existing, current dependency graph; otherwise build a bounded local map from source.

The minimum map is:

```text
module -> function -> caller -> dependent -> test
```

Also record:

- responsibility and non-responsibilities of each affected module;
- shared mutable state, persistence, locks, caches, and lifecycle owners;
- public schemas, receipts, CLI/UI surfaces, and compatibility obligations;
- process, network, credential, native, and external-write boundaries;
- negative invariants and intentionally absent edges;
- dynamic or unresolved dependencies and other evidence uncertainty.

Do not infer an edge from a comment, string example, stale document, or filename alone. Distinguish
observed calls from design intent.

## 2. Produce Impact Rows

Every proposed change must have at least one row with this exact causal chain:

```text
problem -> root cause -> file/function -> risk -> test
```

Add callers, state, contract, rollback, and evidence pointers when material. A proposal without a
root cause or observable test remains a research candidate, not an implementation task.

## 3. Select The Change

Rank candidates by verified user impact, change frequency, dependent breadth, state/authority risk,
coverage weakness, and reversibility. Do not rank by file size or dependency count alone.

For a cross-module or hard-to-reverse decision, compare at least two materially different designs:

- patch the current interface and preserve ownership;
- deepen or move responsibility behind a smaller public interface.

Compare locality, interface size, migration cost, failure behavior, performance, testability, and
rollback. Do not add an adapter for a hypothetical variation with only one implementation unless it
creates an independently useful test or authority boundary.

## 4. Pre-Edit Gate

Before editing:

1. Run the smallest reproducer or characterization test.
2. Freeze protected artifacts and identify user-owned changes.
3. Define the exact public seam and negative invariants.
4. Define target, integration, and full-suite checks.
5. Assign one writer for every path; parallel writers require independent worktrees.

If the user has already authorized implementation and no material choice remains, continue without
pausing. Ask only when a missing decision would change scope, public behavior, external state, cost,
credentials, or destructive action.

## 5. Evidence And Exit

Keep architecture evidence offline and local. Use Markdown/Mermaid or machine-readable JSON; do not
load CDN scripts, upload private paths, or treat generated HTML as trusted evidence.

After integration, refresh the affected architecture slice and verify that observed dependencies,
callers, tests, and boundaries match the intended result. Preserve failed runs as evidence. Close the
unit only when the selected tests pass and an independent review has no unresolved blocking finding.
