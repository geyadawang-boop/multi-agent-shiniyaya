# Verification Protocol

Verification follows ownership and dependency boundaries. No memory file, report, or agent self-claim
is a source of truth by itself.

## 1. Unit Gate

For each worker result:

Match task, attempt and input revision against the active assignment. Accept at most one result
per assignment. Preserve stale replies separately. A late success cannot clear a current failure.
If the input changed, inspect its impact and refresh affected evidence before crediting progress.

1. Verify changed paths are declared and read-only tasks changed nothing.
2. Inspect the actual diff or fixed source bytes.
3. Run syntax/type/lint checks that the repository already defines.
4. Run the smallest test that reproduces the problem and the affected public-contract tests.
5. Confirm every `Applied` claim has a corresponding source change and passing check.
6. Record checks not run and preserve failing output under a new evidence name.

A unit cannot be integrated while a critical failure is unexplained.

## 2. Integration Gate

Integrate predecessors before dependents. After each integration:

- rerun the dependent narrow checks;
- validate schemas, receipts, CLI/UI contracts, and architecture edges affected by the change;
- reject undeclared path overlap or shared-artifact writes;
- refresh exact hashes when a fixed-byte review is required.

Deduplicate audit findings by root cause and affected contract, not by approximate line number. Keep
distinct findings when remediation or authority differs.

## 3. Candidate Gate

At the final candidate:

- run all target suites and the full suite once from a quiescent candidate;
- retain every earlier failing run rather than overwriting it;
- recompute inventories/manifests from current bytes;
- verify gate arithmetic and boundary projections;
- obtain independent Standards and Spec review on the exact candidate.

A skip is acceptable only when named, expected, platform/cooperative in scope, and unrelated to the
claimed capability.

## 4. Reporting Gate

Progress equals completed acceptance gates, not elapsed time or worker message count. Report unit and
overall percentages separately, use ETA ranges, and separate external prerequisites from local work.
A handoff is complete only when it identifies current artifacts, superseded artifacts, protected
state, exact next actions, and tests not run. For unfinished work include active attempt IDs,
input revisions, reserved resources, unresolved effects and the next check that can unblock each.

