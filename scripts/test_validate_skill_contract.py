#!/usr/bin/env python3
"""Regression tests for validate_skill_contract.py."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from validate_skill_contract import classify_prompt, load_cases, routing_metrics, validate


LIVE_ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="multi-agent-skill-contract-")
        base = Path(self.temporary.name)
        self.root = base / "codex"
        self.peer = base / "agents"
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
        shutil.copytree(LIVE_ROOT, self.root, ignore=ignore)
        shutil.copytree(LIVE_ROOT, self.peer, ignore=ignore)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_pristine_pair_passes(self) -> None:
        self.assertEqual(validate(self.root, self.peer), [])

    def test_peer_drift_is_rejected(self) -> None:
        path = self.peer / "references" / "execution-routes.md"
        path.write_text(path.read_text(encoding="utf-8") + "\ndrift\n", encoding="utf-8")
        self.assertIn("peer-drift:references/execution-routes.md", validate(self.root, self.peer))

    def test_missing_openai_metadata_is_rejected(self) -> None:
        (self.root / "agents" / "openai.yaml").unlink()
        self.assertIn("openai-metadata-missing", validate(self.root, None))

    def test_invalid_openai_metadata_yaml_is_rejected(self) -> None:
        path = self.root / "agents" / "openai.yaml"
        path.write_text(
            'interface:\n  default_prompt: "$multi-agent-shiniyaya"\n  broken: [\n',
            encoding="utf-8",
        )
        self.assertIn("openai-metadata-yaml-invalid", validate(self.root, None))

    def test_openai_metadata_shape_drift_is_rejected(self) -> None:
        path = self.root / "agents" / "openai.yaml"
        path.write_text(
            'interface:\n  default_prompt: "Use $multi-agent-shiniyaya."\n',
            encoding="utf-8",
        )
        self.assertIn("openai-metadata-contract-mismatch", validate(self.root, None))

    def test_changed_case_oracle_is_rejected(self) -> None:
        path = self.root / "references" / "routing-evaluation-cases.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        row = next(item for item in rows if item["id"] == "test-en-audit")
        row["expectedRoute"] = "artifact-management"
        path.write_text(
            "\n".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in rows) + "\n",
            encoding="utf-8",
        )
        errors = validate(self.root, None)
        self.assertIn("case-decision-mismatch:test-en-audit:read-only-audit", errors)
        self.assertIn("case-architecture-mismatch:test-en-audit", errors)

    def test_frontmatter_trigger_policy_drift_is_rejected(self) -> None:
        path = self.root / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(
            text.replace(
                "Do not use for ordinary continue/status",
                "Use for ordinary continue/status",
            ),
            encoding="utf-8",
        )
        self.assertIn("frontmatter-policy-mismatch", validate(self.root, None))

    def test_frozen_held_out_drift_is_rejected(self) -> None:
        path = self.root / "references" / "routing-held-out-cases.v1.jsonl"
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.assertIn("held-out-cases-drift", validate(self.root, None))

    def test_frozen_held_out_decisions_pass(self) -> None:
        errors: list[str] = []
        cases = load_cases(
            self.root / "references" / "routing-held-out-cases.v1.jsonl",
            errors,
        )
        self.assertEqual(errors, [])
        for case in cases:
            self.assertEqual(
                classify_prompt(str(case["prompt"])),
                (case["expectedInvocation"], case["expectedRoute"]),
                case["id"],
            )

    def test_unexpected_package_file_is_rejected(self) -> None:
        (self.root / "README.md").write_text("legacy\n", encoding="utf-8")
        self.assertIn("package-file-unexpected:README.md", validate(self.root, None))

    def test_unexpected_peer_package_file_is_rejected(self) -> None:
        (self.peer / "README.md").write_text("legacy\n", encoding="utf-8")
        self.assertIn(
            "peer-package-file-unexpected:README.md",
            validate(self.root, self.peer),
        )

    def test_pycache_content_is_not_hidden_from_package_validation(self) -> None:
        path = self.root / "scripts" / "__pycache__" / "legacy.md"
        path.parent.mkdir()
        path.write_text("legacy\n", encoding="utf-8")
        self.assertIn(
            "package-file-unexpected:scripts/__pycache__/legacy.md",
            validate(self.root, None),
        )

    def test_adversarial_route_precedence(self) -> None:
        cases = {
            "Please provide a status update for the full repository audit using multiple agents.": (False, "none"),
            "Hypothetically, use multiple agents to perform a full repository audit in this example.": (False, "none"),
            "Use multiple agents for a full repository audit against a fixed baseline; only report findings and do not modify files.": (True, "read-only-audit"),
            "Use multiple agents for a full repository audit and pay special attention to this file.": (True, "read-only-audit"),
            "Use multiple agents to run a full repository audit and fix confirmed issues, then report the findings.": (True, "parallel-execution"),
            "Use multiple agents for a full repository audit. Do not only report findings; fix confirmed issues.": (True, "parallel-execution"),
            "Please use multiple agents to give me the status of the full repository audit.": (False, "none"),
            "Implement HTTP status handling across these modules with multiple agents in separate worktrees.": (True, "parallel-execution"),
            "If tests pass, use multiple agents to implement this cross-module change.": (True, "parallel-execution"),
            "Run a multi-agent full repository audit and return deduplicated findings.": (True, "read-only-audit"),
            "For this active multi-agent program, update the resumable handoff from current evidence.": (True, "artifact-management"),
            "Use multiple agents to implement changes in one Skill.": (False, "none"),
            "Explain how a multi-agent full repository audit works.": (False, "none"),
            "Run a multiagent full repository audit and return deduplicated findings.": (True, "read-only-audit"),
            "Use multiple agents to audit and fix the entire repository; do not modify generated files.": (True, "parallel-execution"),
            "Use multiple agents to implement changes in the skill-creator Skill.": (False, "none"),
            "Use multiple agents to redesign the PDF Skill.": (False, "none"),
            "Can you explain how a multi-agent full repository audit works?": (False, "none"),
            "Tell me how a multiagent full repository audit works.": (False, "none"),
            '"Use multiple agents for a full repository audit."': (False, "none"),
            "In a hypothetical example, use multiagent reviewers for a full repository audit.": (False, "none"),
            "If tests pass then use multiple agents to implement this cross-module change.": (True, "parallel-execution"),
            "If tests pass, implement this cross-module change with multiple agents.": (True, "parallel-execution"),
            "Run a multiagent full audit of this codebase and return deduplicated findings.": (True, "read-only-audit"),
            "Use multi agents to audit the entire codebase and report confirmed findings.": (True, "read-only-audit"),
            "Use a multi-agent team to conduct a complete audit of the repository.": (True, "read-only-audit"),
            "Use multiple agents to refactor this cross-module subsystem.": (True, "parallel-execution"),
            "This is only an example of a multiagent full codebase audit.": (False, "none"),
            "Use multiple agents to fix the repository, but do not modify any files.": (False, "none"),
            "What is the status code behavior in this multi-agent implementation?": (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_extended_clause_scope_and_vocabulary_matrix(self) -> None:
        cases = {
            "Use multiple agents to audit the entire repository and not fix issues.": (True, "read-only-audit"),
            "Use multiple agents to audit and fix the entire repository, but only report findings.": (True, "read-only-audit"),
            "Use multiple agents to audit all Skills, but don't write files.": (True, "read-only-audit"),
            "Use multiple agents to patch this subsystem across modules.": (True, "parallel-execution"),
            "Spawn two agents to audit the entire repository.": (True, "read-only-audit"),
            "I need you to use multiple agents to audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to fix package.json.": (False, "none"),
            "Use multiple agents to fix one class.": (False, "none"),
            "Use multiple agents to improve both Skills.": (True, "skill-program"),
            "请用多个 Agent 优化这些 Skills。": (True, "skill-program"),
            "For this ongoing multi-agent effort, create the final report.": (True, "artifact-management"),
            "Use multiple agents to audit the entire repository and recommend fixes.": (True, "read-only-audit"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_ordered_clause_quotes_and_scoped_targets(self) -> None:
        cases = {
            'Review the quoted request "Use multiple agents to audit the entire repository" and translate it.': (False, "none"),
            'Use multiple agents to run the command "full repository audit".': (True, "read-only-audit"),
            "Use multiple agents. Then implement this cross-module change.": (True, "parallel-execution"),
            "Audit the entire repository. Use multiple agents.": (True, "read-only-audit"),
            "Implement the cross-module redesign. Use multiple agents.": (True, "parallel-execution"),
            "For this ongoing multi-agent program, update the handoff and implement confirmed fixes across modules.": (True, "parallel-execution"),
            "Use multiple agents to fix this subsystem across modules; do not make changes to generated files.": (True, "parallel-execution"),
            "Use multiple agents to fix package.json and README.md.": (True, "parallel-execution"),
            "Use multiple agents to fix package.json.": (False, "none"),
            "Use multiple agents to improve $skill-creator and $pdf.": (True, "skill-program"),
            "Use multiple agents to improve the pdf and documents Skills.": (True, "skill-program"),
            'Use multiple agents to translate "full repository audit" into Chinese.': (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate16_generalized_clause_roles_and_targets(self) -> None:
        cases = {
            'Use multiple agents to audit the "entire repository".': (True, "read-only-audit"),
            '请用多个 Agent 全量审计“整个仓库”。': (True, "read-only-audit"),
            'Run the command "npm test", then translate "Use multiple agents to audit the entire repository".': (False, "none"),
            "Use multiple agents to fix this subsystem across modules; do not make any changes to the generated files.": (True, "parallel-execution"),
            "Use multiple agents to fix this subsystem across modules; do not make changes in generated files.": (True, "parallel-execution"),
            "Conduct a full repository audit. Use multiple agents.": (True, "read-only-audit"),
            "Do a full repository audit. Use multiple agents.": (True, "read-only-audit"),
            "对整个仓库做全量审计。请用多个 Agent。": (True, "read-only-audit"),
            "Audit the entire repository. Do not use multiple agents for the audit. Use multiple agents to translate README.md.": (False, "none"),
            "I want you to not only use multiple agents to implement this cross-module change.": (True, "parallel-execution"),
            "Use multiple agents to improve communication and leadership skills.": (False, "none"),
            "Use multiple agents to improve $pdf.": (False, "none"),
            "Use multiple agents to fix Program.cs.": (False, "none"),
            "Use multiple agents to fix main.cpp.": (False, "none"),
            "Use multiple agents to fix App.java.": (False, "none"),
            "Use multiple agents to fix package.json,README.md.": (True, "parallel-execution"),
            "For this ongoing multi-agent initiative, update the handoff.": (True, "artifact-management"),
            "For the active multi-agent program, update the handoff and fix the repository.": (True, "parallel-execution"),
            "Use multiple agents to audit the entire repository in read-only mode. Then implement the confirmed cross-module fixes.": (True, "parallel-execution"),
            "请用多个 Agent 全量审计整个仓库，但不要改动任何文件。": (True, "read-only-audit"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate17_ordered_revisions_and_generalized_vocabulary(self) -> None:
        cases = {
            '"Use multiple agents to audit the entire repository." Please translate it into Chinese.': (False, "none"),
            "Use multiple agents to review the entire repository.": (True, "read-only-audit"),
            'Use multiple agents to review the "entire repository".': (True, "read-only-audit"),
            "Use multiple agents to fix this subsystem across modules; do not modify generated files or any source files.": (False, "none"),
            "请用多个 Agent 跨模块修复这个子系统，但不要修改生成文件或任何源文件。": (False, "none"),
            "Use multiple agents to audit and fix the entire repository; only report findings from the audit. Then implement confirmed fixes across modules.": (True, "parallel-execution"),
            "Use multiple agents to implement this cross-module change. Do not implement it.": (False, "none"),
            "Use multiple agents to audit and fix the entire repository. Do not fix anything.": (True, "read-only-audit"),
            "I want you to not just use multiple agents but also separate worktrees to implement this cross-module change.": (True, "parallel-execution"),
            "使用多个 Agent 全量审计整个仓库。": (True, "read-only-audit"),
            "Use multiple agents to fix main.lua.": (False, "none"),
            "Use multiple agents to fix app.dart.": (False, "none"),
            "Use multiple agents to fix Dockerfile.": (False, "none"),
            "Use multiple agents to write code across modules.": (True, "parallel-execution"),
            "Use multiple agents to apply the required cross-module changes.": (True, "parallel-execution"),
            "For the active multi-agent program, update the handoff and write code across modules.": (True, "parallel-execution"),
            "Use multiple agents to implement this cross-module change. Actually, only audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to audit the entire repository. Instead, implement confirmed fixes across modules.": (True, "parallel-execution"),
            "Use multiple agents to implement confirmed fixes across modules. Instead, only audit the entire repository.": (True, "read-only-audit"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate19_audit_synonyms(self) -> None:
        cases = {
            "Use multiple agents to review the full repository.": (True, "read-only-audit"),
            "Use multiple agents to scan the full repository.": (True, "read-only-audit"),
            "Use multiple agents to inspect the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to perform a full repository review.": (True, "read-only-audit"),
            "Use multiple agents to perform a complete repository review.": (True, "read-only-audit"),
            "Use multiple agents to conduct a comprehensive codebase review.": (True, "read-only-audit"),
            "Use multiple agents to do a whole-project inspection.": (True, "read-only-audit"),
            "Use parallel reviewers for a complete repository inspection.": (True, "read-only-audit"),
            "请使用多个 Agent 完整审阅整个代码库。": (True, "read-only-audit"),
            "请让多个 Agent 对完整仓库进行审查。": (True, "read-only-audit"),
            "Can you use multiple agents to audit the entire repository?": (True, "read-only-audit"),
            "Could you use multiple agents to implement this cross-module change?": (True, "parallel-execution"),
            "能否用多个 Agent 全量审计整个仓库？": (True, "read-only-audit"),
            "Use three agents to audit the entire repository.": (True, "read-only-audit"),
            "Use several agents to implement this cross-module change.": (True, "parallel-execution"),
            "请用三个 Agent 全量审计整个仓库。": (True, "read-only-audit"),
            "Use multiple agents to review the complete repository.": (True, "read-only-audit"),
            "Use multiple agents to perform a repository-wide review.": (True, "read-only-audit"),
            "Use multiple agents to perform a comprehensive repository scan.": (True, "read-only-audit"),
            "请用多个 Agent 全面审查整个仓库。": (True, "read-only-audit"),
            "Use multiple agents to audit the entire repository; do not modify any files. Actually, implement confirmed fixes across modules.": (True, "parallel-execution"),
            "Use multiple agents. Fix app.js.": (False, "none"),
            "请使用多个 Agent。修复 app.js。": (False, "none"),
            "Use multiple agents. Improve $pdf.": (False, "none"),
            "Use multiple agents to implement this cross-module change. Actually, fix app.js.": (False, "none"),
            "Use multiple agents to audit the entire repository. On second thought, implement confirmed fixes across modules.": (True, "parallel-execution"),
            "For this active multi-agent program, update the handoff. Actually, create a simple DOCX unrelated to the program.": (False, "none"),
            "请用多个 Agent 优化 PDF Skill 和 DOCX Skill。": (True, "skill-program"),
            "Use multiple agents to improve PDF Skill & DOCX Skill.": (True, "skill-program"),
            "Use multiple agents to fix .gitignore.": (False, "none"),
            "Use multiple agents to fix CMakeLists.txt.": (False, "none"),
            "Use multiple agents to fix the repository, but do not touch any files.": (False, "none"),
            "请用多个 Agent 修复整个仓库，但不要碰任何文件。": (False, "none"),
            "Use multiple agents to write code across modules. Do not write code.": (False, "none"),
            "Use multiple agents to apply the cross-module changes. Do not apply them.": (False, "none"),
            "Finalize the report for this active multi-agent program.": (True, "artifact-management"),
            "Archive the handoff for this active multi-agent program.": (True, "artifact-management"),
            "For this active multi-agent program, what does the handoff contain?": (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate20_cardinality_revisions_and_order_variants(self) -> None:
        cases = {
            "Please deploy four agents to fix the backend across modules.": (True, "parallel-execution"),
            "Could you ask several agents to remediate issues across modules?": (True, "parallel-execution"),
            "请安排四个 Agent 全面扫描整个项目。": (True, "read-only-audit"),
            "请用多个 Agent 审阅完整代码库并只报告。": (True, "read-only-audit"),
            "Use multiple agents to audit the whole repository. On reflection, fix confirmed issues across modules.": (True, "parallel-execution"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate21_extended_cardinality_forms(self) -> None:
        cases = {
            "Use five agents to audit the entire repository.": (True, "read-only-audit"),
            "Dispatch ten agents to implement fixes across modules.": (True, "parallel-execution"),
            "请安排五个 Agent 全量审计整个仓库。": (True, "read-only-audit"),
            "请协调十个 Agent 跨模块实现修复。": (True, "parallel-execution"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate22_unicode_scope_and_boundary_forms(self) -> None:
        cases = {
            "Use many agents to audit the entire repository.": (True, "read-only-audit"),
            "Use dozens of agents to audit the entire repository.": (True, "read-only-audit"),
            "Use a dozen agents to audit the entire repository.": (True, "read-only-audit"),
            "Use a few agents to implement fixes across modules.": (True, "parallel-execution"),
            "Use two or more agents to implement fixes across modules.": (True, "parallel-execution"),
            "Use one agent to audit the entire repository.": (False, "none"),
            "Use 0 agents to audit the entire repository.": (False, "none"),
            "Use multiple agents to improve PDF-Skill and DOCX-Skill.": (True, "skill-program"),
            "Use multiple agents to improve pdf_skill and docx_skill.": (True, "skill-program"),
            "Use multiple agents to audit the entire 仓库.": (True, "read-only-audit"),
            "Use multiple Ａｇｅｎｔ to audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to audit the entire repository; do not alter any files.": (True, "read-only-audit"),
            "Use multiple agents to audit the entire repository without making changes.": (True, "read-only-audit"),
            "For this active multi-agent program, create an unrelated DOCX.": (False, "none"),
            "Use multiple agents to fix CMakeLists.txt.": (False, "none"),
            "Use multiple agents to fix 配置.py.": (False, "none"),
            "Use multiple agents to fix schema.proto.": (False, "none"),
            "Use multiple agents to audit the entire repository. Upon reconsideration, implement confirmed fixes across modules.": (True, "parallel-execution"),
            "Use multiple agents to implement confirmed fixes across modules. After reconsideration, audit the entire repository.": (True, "read-only-audit"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate23_review_findings_and_overgeneralization_guards(self) -> None:
        cases = {
            "Use 100 agents to audit the entire repository.": (True, "read-only-audit"),
            "Use eleven agents to audit the entire repository.": (True, "read-only-audit"),
            "Use a couple of agents to implement fixes across modules.": (True, "parallel-execution"),
            "Use a pair of agents to implement fixes across modules.": (True, "parallel-execution"),
            "Use hundreds of agents to audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to fix the repository without editing any files.": (False, "none"),
            "Use multiple agents to fix the repository; keep every file unchanged.": (False, "none"),
            "Use multiple agents to fix the repository; make zero file changes.": (False, "none"),
            "Use multiple agents to implement fixes across modules. I changed my mind, audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to implement fixes across modules. Scratch that, audit the entire repository.": (True, "read-only-audit"),
            "For this active multi-agent program, create a standalone DOCX outside the program.": (False, "none"),
            "For this active multi-agent program, create a report that is not part of the project.": (False, "none"),
            "Use multiple agents to fix BUILD.bazel.": (False, "none"),
            "Use multiple agents to fix WORKSPACE.bazel.": (False, "none"),
            "Use multiple agents to fix meson.build.": (False, "none"),
            "Use multiple agents to fix schema.avsc.": (False, "none"),
            "Use multiple agents to improve PDF-Skill plus DOCX-Skill.": (True, "skill-program"),
            "Use multiple agents to improve PDF_Skill alongside DOCX_Skill.": (True, "skill-program"),
            "Use 1 agent to audit the entire repository.": (False, "none"),
            "Use multiple agents to improve communication skills plus leadership skills.": (False, "none"),
            "For this active multi-agent program, create a standalone DOCX outside the program and implement confirmed fixes across modules.": (True, "parallel-execution"),
            "Use multiple agents to fix BUILD.bazel and WORKSPACE.bazel.": (True, "parallel-execution"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate24_numeric_scope_and_artifact_boundaries(self) -> None:
        cases = {
            "Use multiple agents to implement fixes across modules. I changed my mind; audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to implement fixes across modules. Scratch that. Review the entire repository.": (True, "read-only-audit"),
            "Use 1,000 agents to audit the entire repository.": (True, "read-only-audit"),
            "Use a 100-agent team to implement fixes across modules.": (True, "parallel-execution"),
            "Use 1000 agents to audit the entire repository.": (True, "read-only-audit"),
            "Use one hundred agents to audit the entire repository.": (True, "read-only-audit"),
            "Use 2.5 agents to audit the entire repository.": (False, "none"),
            "Use 1.5 agents to audit the entire repository.": (False, "none"),
            "Use multiple agents to fix the repository without changing any files.": (False, "none"),
            "Use multiple agents to fix the repository without editing any files outside src/.": (True, "parallel-execution"),
            "Use multiple agents to fix the repository; keep all files unchanged except src/api.py and src/app.py.": (True, "parallel-execution"),
            "Use multiple agents to implement Python 3.12 support.": (True, "parallel-execution"),
            "Use multiple agents to implement example.com authentication.": (True, "parallel-execution"),
            "Use multiple agents to implement 127.0.0.1 handling.": (True, "parallel-execution"),
            "Use multiple agents to implement the v2.1 migration.": (True, "parallel-execution"),
            "For this active multi-agent program, create an independent DOCX external to the program.": (False, "none"),
            "For this active multi-agent program, create a report for another project.": (False, "none"),
            "For this active multi-agent program, create a standalone repository-wide report outside the program.": (False, "none"),
            "Use multiple agents to improve pdf skill plus docx skill.": (True, "skill-program"),
            "Use multiple agents to improve documentation alongside the PDF Skill.": (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate25_lexical_boundaries_and_common_paraphrases(self) -> None:
        cases = {
            "Use twenty-one agents to audit the entire repository.": (True, "read-only-audit"),
            "Use thirty agents to implement fixes across modules.": (True, "parallel-execution"),
            "Use -2 agents to audit the entire repository.": (False, "none"),
            "Use +2 agents to audit the entire repository.": (False, "none"),
            "Use 1e3 agents to audit the entire repository.": (False, "none"),
            "Use 0x10 agents to audit the entire repository.": (False, "none"),
            "Use multiple agents to fix the repository and make no changes whatsoever.": (False, "none"),
            "Use multiple agents to fix the repository and leave every file untouched.": (False, "none"),
            "Use multiple agents to fix the repository and keep the repository unchanged.": (False, "none"),
            "For this active multi-agent program, create a report external to our program.": (False, "none"),
            "For this active multi-agent program, create a report belonging to another project.": (False, "none"),
            "Use multiple agents to improve PDF Skill together with DOCX Skill.": (True, "skill-program"),
            "Use multiple agents to improve PDF Skill as well as DOCX Skill.": (True, "skill-program"),
            "Use multiple agents to implement user@example.com authentication.": (True, "parallel-execution"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate26_blind_paraphrase_classes(self) -> None:
        cases = {
            "Use minus two agents to audit the entire repository.": (False, "none"),
            "Use negative two agents to audit the entire repository.": (False, "none"),
            "Use multiple agents to fix the repository but change nothing.": (False, "none"),
            "Use multiple agents to fix the repository without touching the repository.": (False, "none"),
            "Use multiple agents to fix the repository but leave the codebase as-is.": (False, "none"),
            "Use multiple agents to fix the repository but keep all repository files intact.": (False, "none"),
            "For this active multi-agent program, create a report outside of our program.": (False, "none"),
            "For this active multi-agent program, create a report that belongs to another project.": (False, "none"),
            "For this active multi-agent program, create a report unconnected to the current program.": (False, "none"),
            "Use multiple agents to improve PDF Skill along with DOCX Skill.": (True, "skill-program"),
            "Use multiple agents to improve PDF Skill in addition to DOCX Skill.": (True, "skill-program"),
            "Use multiple agents to implement example.tech authentication.": (True, "parallel-execution"),
            "Use multiple agents to fix the repository; keep every file unchanged other than src/api.py and src/app.py.": (True, "parallel-execution"),
            "Use multiple agents to fix the repository without modifying files beyond src/.": (True, "parallel-execution"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate27_par_review_classes(self) -> None:
        cases = {
            "Commission 24 agents to conduct a codebase-wide inspection and return findings only.": (True, "read-only-audit"),
            "Put a trio of agents on a complete repository review in read-only mode.": (True, "read-only-audit"),
            "Have half a dozen agents scan the whole project without making edits.": (True, "read-only-audit"),
            "Use negative three agents to audit the entire repository.": (False, "none"),
            "Use a duo of agents to implement fixes across modules.": (True, "parallel-execution"),
            "Have a trio of agents refactor the backend across modules.": (True, "parallel-execution"),
            "Commission six agents to implement the cross-module migration.": (True, "parallel-execution"),
            "For this active multi-agent initiative, explain what the handoff contains.": (False, "none"),
            "Use multiple agents to implement authentication for api.example.org.": (True, "parallel-execution"),
            "Use multiple agents to implement fixes across modules without altering a single byte.": (False, "none"),
            "Use multiple agents to implement fixes across modules; make absolutely no edits.": (False, "none"),
            "Use multiple agents to implement fixes across modules. Never mind; audit the entire repository.": (True, "read-only-audit"),
            "Use multiple agents to implement fixes across modules. Cancel that request; only review the full repository.": (True, "read-only-audit"),
            "Use multiple agents to fix src/a.py and review the full repository without edits.": (True, "read-only-audit"),
            "Use a score of agents to inspect the entire codebase.": (True, "read-only-audit"),
            "Use fewer than two agents to audit the entire repository.": (False, "none"),
            "Use more than one agent to audit the complete repository.": (True, "read-only-audit"),
            "For this active multi-agent program, describe the handoff.": (False, "none"),
            "Use multiple agents to audit the entire repository. Actually, implement fixes across modules and do not modify any files.": (False, "none"),
            "For this active multi-agent program, update the handoff and other current-program artifacts.": (True, "artifact-management"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate28_controller_blind_classes(self) -> None:
        cases = {
            "Half a dozen agents should refactor the backend across modules.": (True, "parallel-execution"),
            "Could you have four sub-agents inspect the whole codebase in read-only mode?": (True, "read-only-audit"),
            "Use multiple agents to implement fixes across modules. No edits at all.": (False, "none"),
            "用多个 agent 实现跨模块修复，全程不要动任何文件。": (False, "none"),
            "Use multiple agents to refactor components/App.jsx.": (False, "none"),
            "Use a handful of agents to audit the entire repository.": (True, "read-only-audit"),
            "用十几个 agent 审计整个项目。": (True, "read-only-audit"),
            "Use multiple agents to upgrade not only the routing Skill but also the logging Skill.": (True, "skill-program"),
            "A bunch of agents should audit the entire repository in read-only mode.": (True, "read-only-audit"),
            "Could you commission a bunch of agents to scan the entire codebase?": (True, "read-only-audit"),
            "Use multiple agents to implement fixes across modules; no modifications whatsoever.": (False, "none"),
            "Use multiple agents to fix contracts/Wallet.sol.": (False, "none"),
            "几十个 agent 全面审查整个仓库，不要修改任何文件。": (True, "read-only-audit"),
            "二十名 agent 并行开发这个跨模块项目。": (True, "parallel-execution"),
            "请派上百个 agent 分批并行优化所有 Skill。": (True, "skill-program"),
            "Three dozen agents must integrate the migration across modules.": (True, "parallel-execution"),
            "Use one agent to audit the entire repository.": (False, "none"),
            "Use negative fifteen agents to audit the entire repository.": (False, "none"),
            "Use fewer than two agents to audit the entire repository.": (False, "none"),
            "user@example.com is the contact for this task.": (False, "none"),
            "Use multiple agents to implement fixes across modules but keep the documentation files unchanged.": (True, "parallel-execution"),
            "Use multiple agents to upgrade the routing Skill as well as the logging Skill.": (True, "skill-program"),
            "Update the communication skills and the writing skills.": (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate29_controller_blind_classes(self) -> None:
        cases = {
            "Roughly a dozen agents ought to audit the whole codebase.": (True, "read-only-audit"),
            "Kindly spin up eight agents to review the entire repository.": (True, "read-only-audit"),
            "Get nine agents to scan the complete codebase.": (True, "read-only-audit"),
            "I want fifteen agents auditing the entire repository.": (True, "read-only-audit"),
            "Please arrange for a dozen agents to inspect the whole project.": (True, "read-only-audit"),
            "Use multiple agents to optimize every module in the repository.": (True, "parallel-execution"),
            "Multiple agents are implementing the migration across modules right now; archive the handoff.": (True, "parallel-execution"),
            "Commission a team of agents for the repository-wide review.": (True, "read-only-audit"),
            "Could you kindly get six agents to fix the flaky integration tests?": (True, "parallel-execution"),
            "Both of those Skills need updates; use multiple agents.": (True, "skill-program"),
            "Use agents to audit the entire repository.": (False, "none"),
            "Have the agents deliver a consolidated audit report for the full repository.": (False, "none"),
            "四个 agent 并行检查所有模块。": (True, "read-only-audit"),
            "让多个 agent 全面体检一遍这个代码库，输出问题清单。": (True, "read-only-audit"),
            "派遣一组 agent 对全仓库做只读审查。": (True, "read-only-audit"),
            "多 Agent 协作优化整个代码库。": (True, "parallel-execution"),
            "全部 Skill 都要升级，用多个 Agent 分批做。": (True, "skill-program"),
            "用多个 Agent 检查所有模块，一个文件都不要改。": (True, "read-only-audit"),
            "让 agent 们分工完成整个仓库的审计。": (True, "read-only-audit"),
            "数十个 agent 排查整个代码库的安全问题。": (True, "read-only-audit"),
            "这几份文档不要动，其余照改：用多个 agent 完成全部模块迁移。": (True, "parallel-execution"),
            "请安排 agent 审计整个项目。": (False, "none"),
            "Use multiple agents to audit the entire repository and recommend fixes.": (True, "read-only-audit"),
            "Use multiple agents to audit the entire repository without making changes.": (True, "read-only-audit"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate30_controller_blind_classes(self) -> None:
        cases = {
            "Might I ask you to deploy a dozen agents for a full codebase audit?": (True, "read-only-audit"),
            "Feel free to have a couple of agents review the entire repository.": (True, "read-only-audit"),
            "Both agents should review the entire codebase.": (True, "read-only-audit"),
            "Have 3 subagents check every file in the project.": (True, "read-only-audit"),
            "Please use multiple agents to overhaul the entire authentication module.": (True, "parallel-execution"),
            "Kindly ask the duo of agents to integrate the changes across modules.": (True, "parallel-execution"),
            "Utilize multiple agents for a complete repo inspection.": (True, "read-only-audit"),
            "Can you have ten agents comb through the entire codebase for dead code?": (True, "read-only-audit"),
            "Please direct multiple agents to perform a complete repository audit.": (True, "read-only-audit"),
            "Use multiple agents to revamp the checkout flow across services.": (True, "parallel-execution"),
            "Arrange for multiple agents to go through the whole codebase.": (True, "read-only-audit"),
            "The agent should check the file.": (False, "none"),
            "请调两个 agent 巡检整个服务。": (True, "read-only-audit"),
            "多 Agent 分头把所有文件过一遍。": (True, "read-only-audit"),
            "让 Agent 们把整个仓库梳理一遍。": (True, "read-only-audit"),
            "请让多个 agent 同时检查所有目录，不要写入任何东西。": (True, "read-only-audit"),
            "派几名 agent 看看所有代码有没有问题。": (True, "read-only-audit"),
            "所有 agent 一起做全项目审查，别改任何东西。": (True, "read-only-audit"),
            "请指派多个 agent 逐个检查全部文件，并且不做任何修改。": (True, "read-only-audit"),
            "用多个 agent 检查这一个模块。": (False, "none"),
            # Documented known limitations of the static router (see the R32.43
            # architecture doc): their current behaviour is frozen on purpose so
            # any accidental change surfaces in this suite.
            "Twenty-five agents should each take a module and refactor it.": (True, "parallel-execution"),  # repaired in c34
            "两打 agent 分头审计全部仓库。": (True, "read-only-audit"),  # repaired in c33
            "使用多个 agent 对全部配置做一次完整审查。": (True, "read-only-audit"),  # repaired in c33
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate31_controller_blind_classes(self) -> None:
        cases = {
            "Would you mind deploying a dozen agents to audit the full repository?": (True, "read-only-audit"),
            "A team of five agents will handle the repository-wide audit.": (True, "read-only-audit"),
            "Use multiple agents to pore over the entire codebase.": (True, "read-only-audit"),
            "Go ahead and use multiple agents for the complete codebase review.": (True, "read-only-audit"),
            "Use multiple agents to validate every module in the repository.": (True, "read-only-audit"),
            "Three bots should audit the entire repository.": (True, "read-only-audit"),
            "Use a squad of agents to review the full repository.": (True, "read-only-audit"),
            "Please enable two agents to audit the complete codebase.": (True, "read-only-audit"),
            "Multiple agents must go over the entire codebase with a fine-tooth comb.": (True, "read-only-audit"),
            "Use multiple agents to modernize the legacy modules across services.": (True, "parallel-execution"),
            "十余个 agent 并行审阅全仓库。": (True, "read-only-audit"),
            "拜托派十二个 agent 把整个项目过一遍。": (True, "read-only-audit"),
            "请多名 agent 检查所有接口，一个都不要放过。": (True, "read-only-audit"),
            "劳驾组织多个 agent 全面巡查整个系统。": (True, "read-only-audit"),
            "十几号 agent 把全仓库过了一遍。": (True, "read-only-audit"),
            "让 agent 团队把整个代码库扫一遍。": (True, "read-only-audit"),
            "请三个 agent 分头通读全部代码。": (True, "read-only-audit"),
            "用多个 agent 把全项目翻一遍。": (True, "read-only-audit"),
            "全组 agent 审计整个代码库，每人负责一个目录。": (True, "read-only-audit"),
            "让一组 agent 把所有服务梳理一次。": (True, "read-only-audit"),
            "We need two agents to each audit half the repository.": (True, "read-only-audit"),  # repaired in c33
            "A group of agents should overhaul the entire system.": (True, "parallel-execution"),
            "Multiple agents are validating the whole codebase right now.": (True, "read-only-audit"),
            "请派三位 agent 通读一遍整个项目。": (True, "read-only-audit"),
            "十来个 agent 把整个仓库查了一遍。": (True, "read-only-audit"),
            "请动员 agent 团队梳理整个代码库。": (True, "read-only-audit"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate33_limitation_closures(self) -> None:
        cases = {
            "We need two agents to each audit half the repository.": (True, "read-only-audit"),
            "Two agents should audit half of the repository.": (True, "read-only-audit"),
            "Four agents will separately review the entire codebase.": (True, "read-only-audit"),
            "两打 agent 分头审计全部仓库。": (True, "read-only-audit"),
            "使用多个 agent 对全部配置做一次完整审查。": (True, "read-only-audit"),
            "请多个 agent 做一次全面检查。": (True, "read-only-audit"),
            "Have three agents each inspect a quarter of the codebase.": (True, "read-only-audit"),
            "Five workers should each review different halves of the repository.": (True, "read-only-audit"),
            # remaining limitation: the generic verb "take" after a distributive stays unrouted
            "Twenty-five agents should each take a module and refactor it.": (True, "parallel-execution"),  # repaired in c34
            # design decisions that stay negative by contract
            "Use agents to audit the entire repository.": (False, "none"),
            "The agent should check the file.": (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)

    def test_candidate34_take_and_description_alignment(self) -> None:
        cases = {
            "Twenty-five agents should each take a module and refactor it.": (True, "parallel-execution"),
            "Six workers will each take a service and migrate it.": (True, "parallel-execution"),
            "Two agents should take the module and fix it.": (True, "parallel-execution"),
            # polysemous take without a follow-up build/audit signal stays negative
            "Two agents should take a look at the repository.": (False, "none"),
            "The agents each take a break after integration.": (False, "none"),
            # a bare unqualified codebase is not a full-repo scope by contract (zh/en aligned)
            "Two agents will take turns inspecting the codebase.": (False, "none"),
        }
        for prompt, expected in cases.items():
            self.assertEqual(classify_prompt(prompt), expected, prompt)
        skill = (self.root / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("workers, bots, runners", skill)
        self.assertIn("workers/bots/runners", skill)

    def test_metrics_cover_balanced_bilingual_splits_and_routes(self) -> None:
        errors: list[str] = []
        cases = load_cases(self.root / "references" / "routing-evaluation-cases.jsonl", errors)
        self.assertEqual(errors, [])
        metrics = routing_metrics(cases)
        self.assertEqual(metrics["total"], 453)
        self.assertEqual(
            metrics["splits"]["dev"],
            {
                "total": 434,
                "positive": 302,
                "negative": 132,
                "languages": ["en", "zh"],
                "routes": [
                    "artifact-management",
                    "parallel-execution",
                    "read-only-audit",
                    "skill-program",
                ],
            },
        )
        self.assertEqual(
            metrics["splits"]["test"],
            {
                "total": 19,
                "positive": 8,
                "negative": 11,
                "languages": ["en", "zh"],
                "routes": [
                    "artifact-management",
                    "parallel-execution",
                    "read-only-audit",
                    "skill-program",
                ],
            },
        )
        for split in ("dev", "test"):
            values = metrics["splits"][split]
            self.assertGreaterEqual(values["positive"], 4)
            self.assertGreaterEqual(values["negative"], 4)
            self.assertEqual(values["languages"], ["en", "zh"])
            self.assertEqual(
                values["routes"],
                ["artifact-management", "parallel-execution", "read-only-audit", "skill-program"],
            )


if __name__ == "__main__":
    unittest.main()
