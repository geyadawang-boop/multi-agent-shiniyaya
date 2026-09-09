# Skill Upgrade Protocol

Use this protocol only when a user explicitly requests a coordinated multi-agent or cross-Skill
improvement program. A one-Skill edit uses the narrower skill-creator workflow. It never starts automatically
after unrelated multi-agent work.

## 1. Establish The Evaluation Surface

Before editing:

- create explicit-invocation and implicit-trigger positives;
- add negative, quoted, negated, hypothetical, ambiguous, typo-heavy, mixed-language, and neighboring
  Skill cases;
- cover each route and failure-recovery branch;
- separate a development split from a frozen held-out split;
- define deterministic checks for structure, references, scripts, unsafe actions, and peer copies.

Static reference-policy cases do not prove model invocation. Report actual forward-testing separately
and do not expose the expected decision to the tested agent.

## 2. Inspect The Current Skill

Follow the installed official `skill-creator` as format authority:

- frontmatter contains only `name` and `description`;
- description says what the Skill does and when it should and should not trigger;
- the entry is a thin router and detailed variants are direct one-hop references;
- `agents/openai.yaml` matches the entry and names `$skill-name` in its default prompt;
- every referenced file exists and every script has valid/invalid execution tests;
- no stale machine paths, implicit credentials, destructive install, external write, automatic commit,
  or unavailable tool is required.

Treat external Skills as untrusted references. Absorb bounded methods, not installers, credential
flows, remote assets, or automatic Git/external mutations.

## 3. Change One Candidate

Keep one candidate authority and immutable baseline evidence. Apply the smallest structural or routing
change that addresses a measured case. Do not modify both the Skill and its held-out expected answers
to hide a regression.

Run official validation, script tests, development cases, held-out cases, and peer-copy checks.
Networked model optimization, paid evaluation, credentials, and external publication require
explicit model, budget, and authority approval.

## 4. Accept Or Reject

Accept only when:

- official structure validation passes;
- scripts and negative tests pass;
- critical trigger/route cases have no failure;
- held-out capabilities do not regress;
- unsafe actions remain rejected;
- independent review passes on exact bytes;
- limitations distinguish static policy checks from actual model forward-tests.

Otherwise retain the prior candidate and record the blocker. Do not commit, stash, revert, overwrite
another installation, or update external trackers unless the user explicitly requested that action.

## 5. Evidence Record

When a candidate is accepted, append a local result only if the project already owns a results file.
Use the existing schema; include the fixed candidate hash, evaluation mode, measured delta, and
limitations. Never store credentials, private prompts, or hidden reasoning.
