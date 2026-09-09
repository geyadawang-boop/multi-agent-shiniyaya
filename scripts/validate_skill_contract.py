#!/usr/bin/env python3
"""Validate the local multi-agent-shiniyaya routing and structure contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - reported as a validation failure
    yaml = None


ALLOWED_ROUTES = {
    "none",
    "read-only-audit",
    "parallel-execution",
    "skill-program",
    "artifact-management",
}
EXPECTED_DESCRIPTION = (
    "用于用户明确要求多 Agent（或 workers/bots/runners 等同义称呼）、多个 Codex tasks/worktrees 或 parallel reviewers 进行并行开发、"
    "全量代码审计、所有 Skill/跨 Skill 协同，以及活动多 Agent 项目的 GROUPS/FLEET/report/handoff。"
    "Use when the user explicitly requests multiple agents (or synonyms such as workers, bots, runners), parallel reviewers, or Codex tasks/worktrees "
    "for implementation, a full audit, coordinated all-Skill work, or artifacts for an active multi-agent "
    "program. Do not use for ordinary continue/status, single-file work, one-Skill edits, simple DOCX "
    "conversion, or conceptual, quoted, hypothetical, or negated multi-agent requests."
)
FROZEN_HELD_OUT_SHA256 = "285AF0A983A830D098C2C5727775445A826E82C92A7C6C0027C1264BC29C870E"
MANAGED_RELATIVE_PATHS = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/architecture-first-change-control.md",
    "references/execution-routes.md",
    "references/agent-prompt-template.md",
    "references/batch-size-formula.md",
    "references/docx-structure.md",
    "references/plan-creation-template.md",
    "references/routing-evaluation-cases.jsonl",
    "references/routing-held-out-cases.v1.jsonl",
    "references/results.tsv",
    "references/skill-upgrade-protocol.md",
    "references/verification-protocol.md",
    "scripts/test_validate_skill_contract.py",
    "scripts/validate_skill_contract.py",
)


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value.strip().lower()))


def classify_prompt(prompt: str) -> tuple[bool, str]:
    english_cardinality = (
        r"(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
        r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
        r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
        r"(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?"
        r"(?:[- ](?:dozen|score|hundred|thousand)s?)?|"
        r"(?:[1-9]\d{0,2})[- ](?:dozen|score|hundred|thousand)s?|"
        r"(?:two|three|four|five|six|seven|eight|nine|ten)[- ](?:dozen|score|hundred|thousand)s?|"
        r"several|multiple|"
        r"many|numerous|dozens?|hundreds?|thousands?|a dozen|a few|a couple|a pair|"
        r"a duo|a trio|half a dozen|a score|a handful|a bunch|duo|trio|pair|couple|dozen|score|handful|bunch|"
        r"both|two or more|more than one|parallel|"
        r"(?<![\w.+-])(?:[1-9]\d{0,2}(?:,\d{3})+|[2-9]|[1-9]\d+)(?![\w.,]))"
    )
    english_agents = rf"(?:{english_cardinality})(?:\s+of)?[- ](?:sub[- ]?)?(?:agents?|bots?|workers?|runners?)"
    # The cardinality fragment is shared by each English allocation form, including comma-separated
    # and hyphenated counts, while preserving the historical Chinese and program-context branches.
    program_pattern = (
        r"多\s*agent|多个\s*agent|多(?:个|名)\s*agent|(?:两|二|三|四|五|六|七|八|九|十)(?:个|名|号|位)\s*agent|"
        r"(?:十几|几十|数百|数十|几百|上百|十余|[一二两三四五六七八九十百]+来)(?:个|名|号|位)\s*agent|"
        r"[一两二三四五六七八九十]{1,2}打(?:个|名|号|位)?\s*agent|"
        r"(?:一[组批]|两[组队]|三[组队]|全[组队]|整组)(?:个|名|号|位)?\s*agent|"
        r"[一二两三四五六七八九十百千余]{2,4}(?:个|名|号|位)\s*agent|"
        r"一些\s*agent|若干(?:个|名)?\s*agent|几[个名]\s*agent|所有\s*agent|全部\s*agent|agent\s*们|agent\s*(?:团队|组|群)|分批并行|"
        rf"{english_agents}|multi[- ]?agents?|parallel reviewers|codex tasks|worktrees"
    )
    allocation_pattern = (
        r"(?:use|using|with|have|let|put|commission|deploy|assign|dispatch|spawn|ask|coordinate|organize|orchestrate|through|get|arrange|spin up|utilize|employ|leverage|direct|enable|allow)(?:ing)? "
        r"(?:a\s+|an\s+|the\s+)?(?:team\s+of\s+)?"
        rf"(?:{english_agents}|multi[- ]?agents?|parallel reviewers|(?:a\s+|an\s+|the\s+)?(?:team|group|squad|crew|batch)s?\s+of\s+(?:agents?|bots?|workers?|runners?))|"
        rf"(?:{english_agents}|(?:a\s+|an\s+|the\s+)?(?:team|group|squad|crew|batch)s?\s+of\s+(?:agents?|bots?|workers?|runners?))"
        rf".{{0,20}}(?:(?:to |will |should |must |can |could |are |is |ought to )?"
        rf"(?:(?:each|both|all|separately|individually|respectively|independently|simultaneously|concurrently) ){{0,2}})?"
        r"(?:audit|review|scan|inspect|inspection|implement|integrate|fix|repair|refactor|develop|build|conduct|perform|check|go through|comb through|walk through|go over|pore over|handle|tackle|manage|validate|verify|overhaul|revamp|modernize|rework|redo|take)(?:ing)?|(?:validat|verif|handl|tackl|manag|integrat|chang|configur|improv|optimiz|updat|creat|remov|delet|moderniz|rewrit|upgrad|remediat|migrat)ing\b|"
        r"parallel reviewers.{0,20}(?:audit|review|scan|implement|fix)|"
        r"(?:active |current |ongoing |this )?multi[- ]?agent (?:full |complete |comprehensive )?"
        r"(?:(?:repository|codebase|project) )?(?:audit|review|program|project|implementation|development|effort|initiative|reviewers?)|"
        r"(?:active |current |ongoing |this )?multiple agents (?:program|project)|codex tasks|worktrees|分批并行|"
        r"(?:用|使用|让|由|通过|派|安排|协调|组织|调度|调|指派|抽调|召集)(?:多\s*agent|多个\s*agent|多(?:个|名)\s*agent|(?:两|二|三|四|五|六|七|八|九|十)(?:个|名|号|位)\s*agent|"
        r"(?:十几|几十|数百|数十|几百|上百|十余|[一二两三四五六七八九十百]+来)(?:个|名|号|位)\s*agent|(?:一[组批]|两[组队]|三[组队]|全[组队]|整组)(?:个|名|号|位)?\s*agent|"
        r"[一二两三四五六七八九十百千余]{2,4}(?:个|名|号|位)\s*agent|"
        r"一些\s*agent|若干(?:个|名)?\s*agent|几[个名]\s*agent|所有\s*agent|全部\s*agent|agent\s*们|agent\s*(?:团队|组|群)|[一两二三四五六七八九十]{1,2}打(?:个|名|号|位)?\s*agent)|"
        r"(?:多\s*agent|多个\s*agent|多(?:个|名)\s*agent|(?:两|二|三|四|五|六|七|八|九|十)(?:个|名|号|位)\s*agent|"
        r"(?:十几|几十|数百|数十|几百|上百|十余|[一二两三四五六七八九十百]+来)(?:个|名|号|位)\s*agent|(?:一[组批]|两[组队]|三[组队]|全[组队]|整组)(?:个|名|号|位)?\s*agent|"
        r"[一二两三四五六七八九十百千余]{2,4}(?:个|名|号|位)\s*agent|"
        r"一些\s*agent|若干(?:个|名)?\s*agent|几[个名]\s*agent|所有\s*agent|全部\s*agent|agent\s*们|agent\s*(?:团队|组|群)|[一两二三四五六七八九十]{1,2}打(?:个|名|号|位)?\s*agent).{0,16}"
        r"(?:审计|检查|审阅|审查|排查|体检|巡检|巡查|巡视|梳理|通读|开发|实现|修复|重构|优化|升级|迁移|完善|(?:过|翻|扫|查|走)了?一遍|各看)|"
        r"(?:这次|当前|本次)?.{0,12}(?:多\s*agent|多个\s*agent)\s*(?:项目|工程)"
    )
    audit_pattern = (
        r"全量(?:审计|审阅|审查|检查|扫描)|全面(?:审计|审阅|审查|检查|扫描|体检|排查|巡检|巡查|巡视|梳理|通读)|整个项目认真过一遍|"
        r"(?:检查|扫描|审计|审阅|审查|排查|体检|巡检|巡查|巡视|梳理|通读|看看).{0,24}(?:整个|全部|完整|全面|所有|全)(?:代码库|仓库|项目|模块|文件|目录|代码|服务|系统|站点|接口|页面|端点)|"
        r"(?:所有|全部)(?:文件|代码|目录|模块).{0,6}(?:过|翻|扫|查|走)了?一遍|"
        r"(?:做|进行|完成)?一?(?:次|遍|下)?(?:完整|全面|全量)的?(?:审查|审计|检查|梳理|排查|体检|巡检)(?:[。；，]|$)|"
        r"(?:完整|整个|全部|全|所有)(?:代码库|仓库|项目|库|服务|系统|站点|接口|页面|端点).{0,24}(?:审阅|审查|检查|扫描|审计|排查|体检|巡检|巡查|巡视|梳理|通读|(?:过|翻|扫|查|走)了?一遍)|"
        r"(?:完整|全面|全量)(?:审阅|审查|检查|扫描|审计).{0,16}(?:整个|全部)?(?:代码库|仓库|项目)|"
        r"(?:完整|整个|全部)(?:代码库|仓库|项目).{0,16}(?:审阅|审查|检查|扫描|审计)|"
        r"(?:full|complete|comprehensive|entire|whole)[- ](?:repository|repo|codebase|project) "
        r"(?:audit|review|scan|inspection)|"
        r"(?:repository|repo|codebase|project)[- ]wide (?:audit|review|scan|inspection)|"
        r"(?:full|complete|comprehensive) audit(?: of)? (?:the |this )?"
        r"(?:repository|repo|codebase|project)|full-codebase scan|thorough (?:repository |codebase )?scan|"
        r"audit (?:the )?(?:full|complete|comprehensive|entire|whole) (?:repository|repo|codebase|project)|"
        r"(?:audit|review|scan|inspect|check|comb through|go through|walk through|go over|pore over|validate|verify|validating|verifying).{0,40}"
        r"(?:full|complete|comprehensive|entire|whole|every|all|half (?:the|of the)|a quarter of the|quarter of the|two thirds of the|different (?:halves|quarters|sections|parts) of the) "
        r"(?:repository|repo|codebase|project)|"
        r"(?:full|complete|comprehensive|entire|whole) (?:repository|repo|codebase|project)"
        r".{0,40}(?:audit|review|scan|inspect|inspection|check|go over|pore over|validate|verify|validating|verifying)|"
        r"(?:check|comb through|go through|walk through|go over|pore over|validate|verify|audit|review|scan|inspect) (?:every|all) "
        r"(?:files?|modules?|code|documents?) (?:in|across) (?:the )?(?:repository|repo|codebase|project)"
    )
    build_pattern = (
        r"开发|实现|重构|修复|整改|优化|更新|升级|迁移|修改|创建|编辑|编写|"
        r"新增|添加|删除|移除|配置|"
        r"\b(?:redesign|implement|integrate|fix|repair|refactor|develop|build|remediate|"
        r"update|upgrade|migrate|modify|change|create|improve|optimize|optimise|overhaul|revamp|rework|redo|patch|edit|rewrite|add|"
        r"remove|delete|configure|modernize|rearchitect)(?:ing)?\b|(?:handl|handl|tackl|manag|integrat|chang|configur|improv|optimiz|updat|creat|remov|delet|moderniz|rewrit|upgrad|remediat|migrat)ing\\b|"
        r"\bwrite (?:code|source|implementation|changes?|fix(?:es)?)\b|"
        r"\bapply (?:the )?(?:required )?(?:cross[- ]module )?(?:changes?|fix(?:es)?|patch)\b|"
        r"\bmake (?:the )?(?:required )?(?:code |source |cross[- ]module )?changes\b"
    )

    stripped_prompt = prompt.strip()
    if any(re.fullmatch(pattern, stripped_prompt, re.DOTALL) for pattern in (
        r"`[^`]*`", r'"[^"]*"', r"'[^']*'", r"“[^”]*”", r"「[^」]*」",
    )) or prompt.lstrip().startswith(">"):
        return False, "none"
    quoted_span_pattern = re.compile(
        r"`[^`]*`|\"[^\"]*\"|“[^”]*”|「[^」]*」|"
        r"(?<![a-z0-9])'[^'\r\n]+'(?![a-z0-9])",
        re.IGNORECASE,
    )
    def replace_quoted_span(match: re.Match[str]) -> str:
        prefix = normalize(prompt[max(0, match.start() - 96):match.start()])
        suffix = normalize(prompt[match.end():match.end() + 96])
        if re.search(
            r"(?:translate|quoted?).{0,40}$|"
            r"(?:review|analy[sz]e|summarize) (?:the |this )?(?:quoted? )?"
            r"(?:request|phrase|text|statement|wording).{0,12}$|"
            r"(?:翻译|引号|引用).{0,24}$|"
            r"(?:审阅|分析|总结).{0,12}(?:请求|短语|文本|内容).{0,8}$",
            prefix,
        ) or re.search(
            r"^(?:[,.;:]\s*)?(?:please\s+)?(?:translate|review|analy[sz]e|summarize)\b|"
            r"^(?:[，。；：]\s*)?(?:请)?(?:翻译|审阅|分析|总结)",
            suffix,
        ):
            return " "
        return match.group(0)[1:-1]

    semantic_text = quoted_span_pattern.sub(replace_quoted_span, prompt)
    semantic_text = "\n".join(
        line for line in semantic_text.splitlines() if not line.lstrip().startswith(">")
    )
    semantic_text = re.sub(
        rf"\b(?:(?:minus|negative)\s+(?:{english_cardinality})|(?:fewer|less)\s+than\s+(?:two|2))"
        rf"(?:\s+of)?[- ](?:sub[- ]?)?agents?\b",
        " invalid-agent-count ",
        semantic_text,
        flags=re.IGNORECASE,
    )
    text = normalize(semantic_text)
    if not text:
        return False, "none"

    scoped_no_write = re.compile(
        r"(?:do not|don't|dont|never)\s+(?:"
        r"make\s+(?:any\s+)?changes?\s+(?:to|in)|"
        r"(?:edit|modify|change|write)\s+(?:(?:to|in)\s+)?)\s*"
        r"(?:the\s+)?(?:source\s+)?(?:generated|fixtures?|test|documentation|docs|report|temporary|temp)"
        r"(?:\s+files?)?|"
        r"(?:不要|别|不)(?:修改|改动|编辑|写入|写).{0,16}"
        r"(?:生成|测试|文档|报告|临时)(?:文件|代码)?",
    )
    mixed_scope_global_no_write_pattern = re.compile(
        r"(?:do not|don't|dont|never).{0,48}"
        r"(?:generated|fixture|test|documentation|docs|report|temporary|temp)(?:\s+files?)?"
        r".{0,24}(?:or|and)\s+(?:(?:any|all)\s+)?(?:source\s+|code\s+)?files?\b|"
        r"(?:不要|别|不).{0,32}(?:生成|测试|文档|报告|临时)(?:文件|代码)?"
        r".{0,16}(?:或|和|以及)(?:任何|全部)(?:源)?(?:文件|代码)"
    )
    scoped_write_exception_pattern = re.compile(
        r"without (?:editing|altering|modifying|changing|touching) (?:any |all |the )?files?\s+(?:outside(?: of)?|beyond)\b|"
        r"keep (?:every|all|each) files? unchanged\s+(?:except(?: for)?|other than|apart from)\b|"
        r"(?:without|while) (?:editing|altering|modifying|changing|touching) "
        r"(?:any |all |the )?files?\s+(?:except(?: for)?|other than|apart from)\b"
    )
    global_no_write_pattern = re.compile(
        r"(?:do not|don't|dont|never) (?:edit|modify|change|alter|write|touch) "
        r"(?:anything|any files?|all files?|files?|source files?|the source(?: code)?|"
        r"the (?:repository|codebase))(?: (?:at all|yet))?(?:\s*[.;,]|$)|"
        r"(?:do not|don't|dont|never) make (?:any |file |source |code )?changes"
        r"(?:\s+(?:at all|yet))?(?:\s*[.;,]|$)|"
        r"(?:do not|don't|dont|never) touch (?:anything|any files?|all files?|the source|"
        r"the (?:repository|codebase))(?:\s*[.;,]|$)|"
        r"without (?:(?:making|any) )?(?:source|code|file)? changes|"
        r"without (?:any )?edits?|"
        r"without (?:editing|altering|modifying|changing|touching) "
        r"(?:anything|(?:any |all |the )?files?|the (?:repository|codebase|project))|"
        r"without (?:altering|changing|modifying|touching) a single (?:byte|line|file)|"
        r"without (?:(?:making|performing) )?(?:any |a single )?(?:edits?|modifications?|writes?)|"
        r"make (?:absolutely )?no (?:edits?|modifications?|writes?)|"
        r"make (?:no|zero) (?:file |source |code )?changes|keep (?:every|all|each) files? unchanged|"
        r"avoid (?:all|any) (?:file |source |code )?changes|"
        r"leave (?:(?:all|any|every|each) )?files? untouched|"
        r"(?:change|modify|edit|write|touch) nothing|"
        r"leave (?:the )?(?:repository|codebase|project|source|code) (?:unchanged|untouched|intact|as[- ]is)|"
        r"keep (?:(?:all|every|each|the) )?(?:repository |codebase |project |source |code )?"
        r"(?:files? )?(?:unchanged|untouched|intact|as[- ]is)|"
        r"keep (?:the )?(?:repository|codebase|project) unchanged|"
        r"(?:no writes?|no changes|no edits?|no modifications?)(?:\s+(?:at all|whatsoever|period))?(?:\s*[.;,]|$)|"
        r"(?:不要|别|不)(?:修改|改动|编辑|写入|写|改)(?:任何|全部)?"
        r"(?:文件|代码|源文件|仓库|项目|东西)(?:[。；，]|$)|"
        r"(?:不|不要|别|无需)(?:做|进行)(?:任何)?(?:修改|改动|调整|写入|变更)(?:[。；，]|$)|"
        r"(?:不要|别|不)(?:碰|触碰|动|改)(?:任何|全部)?(?:文件|代码|源文件|仓库|项目)(?:[。；，]|$)|"
        r"(?:一个|任何|全部|所有)?(?:文件|代码|源文件|仓库|项目)(?:都|也|均)?"
        r"(?:不要|别|不|不能)(?:修改|改动|编辑|写入|写|碰|触碰|动|改)(?:[。；，]|$)|"
        r"(?:保持只读|不落盘|不写入文件)(?:[。；，]|$)"
    )

    def has_global_no_write(value: str) -> bool:
        no_write_value = scoped_no_write.sub(" ", value)
        return bool(mixed_scope_global_no_write_pattern.search(value)) or (
            not scoped_write_exception_pattern.search(no_write_value)
            and bool(global_no_write_pattern.search(no_write_value))
        )

    global_no_write = has_global_no_write(text)

    clauses = [
        value
        for value in re.split(
            r";+|\n+|[。；：]+|\.(?:\s+|$)|,\s*(?:but|however|yet)\s+|"
            r"\bbut\b(?!\s+also\b)|\band instead\b|"
            r"，(?:但|但是|不过|而是)",
            semantic_text,
        )
        if normalize(value)
    ]
    routes: set[str] = set()
    context_allocation = False
    context_audit = False
    context_all_skill = False
    context_active_program = False
    pending_audit = False
    pending_build = False
    pending_all_skill = False
    pending_artifact = False
    pending_active_program = False
    for raw_clause in clauses:
        all_skill_requirement = False
        clause = normalize(raw_clause)
        revision_signal = bool(re.match(
            r"^(?:actually|instead|never mind|cancel that request|on second thought|on reflection|on further reflection|upon reconsideration|after reconsideration|upon further consideration|i changed my mind|scratch that|correction|to correct that|change that to|revise that to)"
            r"(?:\s*[,;:]\s*|\s+|$)|"
            r"^(?:实际上|改为|更正|修正|换成|经过再考虑)(?:[，,；;：:]?\s*)",
            clause,
        ))
        if revision_signal:
            clause = re.sub(
                r"^(?:actually|instead|never mind|cancel that request|on second thought|on reflection|on further reflection|upon reconsideration|after reconsideration|upon further consideration|i changed my mind|scratch that|correction|to correct that|change that to|revise that to)"
                r"(?:\s*[,;:]\s*|\s+|$)|"
                r"^(?:实际上|改为|更正|修正|换成|经过再考虑)(?:[，,；;：:]?\s*)",
                "",
                clause,
                count=1,
            )
            routes.clear()
            context_audit = False
            context_all_skill = False
            context_active_program = False
            global_no_write = has_global_no_write(clause)
            pending_audit = False
            pending_build = False
            pending_all_skill = False
            pending_artifact = False
            pending_active_program = False
        build_signal = False
        for match in re.finditer(build_pattern, clause):
            prefix = clause[max(0, match.start() - 32):match.start()]
            if re.search(
                r"(?:do not|don't|dont|never|not|avoid|without|不要|别|无需|不|对(?:全部|所有|整个|这些|该|其)?[^，。；]{0,6}|把(?:全部|所有|整个|这些|该)?[^，。；]{0,6})\s*$",
                prefix,
            ):
                continue
            build_signal = True
            break
        audit_signal = bool(re.search(audit_pattern, clause))
        if re.search(r"^(?:please\s+)?continue .*\baudit\b", clause):
            audit_signal = True
        artifact_signal = bool(re.search(
            r"\bfleet\b|\bgroups\b|\bdocx\b|handoff|\breport\b|\bplan\b|报告|计划",
            clause,
        ))
        artifact_rejected = artifact_signal and bool(re.search(
            r"\bunrelated\b|\bseparate\b|\bstandalone\b|\bindependent\b|"
            r"\boutside (?:of )?(?:the )?(?:this |our |current )?(?:program|project)\b|"
            r"\bexternal to (?:the )?(?:this |our |current )?(?:program|project)\b|"
            r"\b(?:for|belong(?:s|ing)? to|intended for) (?:a )?(?:another|different) (?:program|project)\b|"
            r"\bunconnected to (?:the )?(?:this |our |current )?(?:program|project)\b|"
            r"\bnot part of (?:the )?(?:this |our |current )?(?:program|project)\b|"
            r"无关|另一个|不相关", clause
        ))
        if artifact_rejected:
            artifact_signal = False
        if artifact_signal and not re.search(
            r"开发|实现|重构|修复|整改|优化|升级|迁移|修改|编辑|"
            r"新增|添加|删除|移除|配置|"
            r"\b(?:redesign|implement|integrate|fix|repair|refactor|develop|build|remediate|"
            r"upgrade|migrate|modify|change|improve|patch|edit|rewrite|add|remove|delete|"
            r"configure)\b|"
            r"\bwrite (?:code|source|implementation|changes?|fix(?:es)?)\b|"
            r"\bapply (?:the )?(?:required )?(?:cross[- ]module )?(?:changes?|fix(?:es)?|patch)\b|"
            r"\bmake (?:the )?(?:required )?(?:code |source |cross[- ]module )?changes\b",
            clause,
        ):
            build_signal = False
        dollar_skill_targets = set(re.findall(r"\$[a-z0-9-]+", clause))
        explicit_named_skill_pair = bool(re.search(
            r"\b(?!skills?\b)[A-Za-z0-9-]+\s+Skill\s*(?:and|plus|alongside|along with|together with|as well as|in addition to|but also|,|&|和|与|、)\s*"
            r"(?:the\s+)?[A-Za-z0-9-]+\s+Skill\b|"
            r"\b(?!skills?\b)[A-Za-z0-9-]+\s*(?:and|plus|alongside|along with|together with|as well as|in addition to|but also|,|&|和|与|、)\s*"
            r"(?:the\s+)?[A-Za-z0-9-]+\s+Skills\b",
            raw_clause,
            re.IGNORECASE,
        )) or bool(re.search(
            r"\b[A-Za-z0-9][A-Za-z0-9_-]*[-_]skills?\s*(?:and|plus|alongside|along with|together with|as well as|in addition to|,|&|和|与|、)\s*"
            r"(?:the\s+)?[A-Za-z0-9][A-Za-z0-9_-]*[-_]skills?\b",
            raw_clause,
            re.IGNORECASE,
        ))
        if explicit_named_skill_pair and re.search(
            r"\b(?:communication|leadership|documentation|management|engineering|development|"
            r"testing|test|design|writing|coding|programming|project|team|soft|life|language|"
            r"people|business|technical|general|domain)\s+skills?\s+"
            r"(?:and|plus|alongside|along with|together with|as well as|in addition to|,)\s+[A-Za-z0-9-]+\s+skills?\b|"
            r"\b(?:communication|leadership|documentation|management|engineering|development|"
            r"testing|test|design|writing|coding|programming|project|team|soft|life|language|"
            r"people|business|technical|general|domain)\s+"
            r"(?:and|plus|alongside|along with|together with|as well as|in addition to|,)\s+[A-Za-z0-9-]+\s+skills?\b",
            raw_clause,
            re.IGNORECASE,
        ):
            explicit_named_skill_pair = False
        all_skill_signal = len(dollar_skill_targets) >= 2 or explicit_named_skill_pair or bool(re.search(
            r"所有\s*skills?|每个\s*skills?|全部\s*skills?|跨\s*skills?|all[- ]skills?|"
            r"(?:all|every|each|both) of (?:the |those |these |our )?skills?|both skills|every skill|each skill|these skills|"
            r"cross[- ]skill|multiple skills|two skills|three skills|several skills|\d+ skills|"
            r"(?:两个|多个|这些|若干)\s*skills?",
            clause,
        ))
        if all_skill_signal and re.search(r"\b(?:audit|review|scan)\b|审计|检查|扫描", clause):
            audit_signal = True
        active_program_signal = bool(re.search(
            r"(?:active|current|ongoing|this|our ongoing).{0,32}"
            r"(?:multi[- ]?agent|multiple agents) (?:program|project|effort|initiative)|"
            r"(?:active|current|ongoing|this).{0,24}(?:program|project).{0,40}"
            r"(?:multi[- ]?agents?|multiple agents)|"
            r"(?:这次|当前|本次)?.{0,12}(?:多\s*agent|多个\s*agent)\s*(?:项目|工程)",
            clause,
        ))
        artifact_action_stripped = re.sub(
            r"\b(?:create|write|generate|update|finalize|archive)\b"
            r"(?:(?!\b(?:and|then)\b).){0,80}\b(?:docx|report|handoff|plan|fleet|groups)\b",
            " ",
            clause,
        )
        independent_build_signal = bool(re.search(build_pattern, artifact_action_stripped))
        artifact_rejection_is_whole_clause = artifact_rejected and not (
            audit_signal or all_skill_signal or independent_build_signal
        )
        if artifact_rejection_is_whole_clause:
            # An unrelated artifact cannot inherit the active program's write route. Preserve a
            # separately explicit broad engineering action in the same clause.
            continue
        negated_allocation = bool(re.search(
            rf"(?:never|do not|don't|dont|not(?! (?:only|just)\b)|avoid|without|instead of|rather than|"
            rf"不要|别|无需|不使用|不用).{{0,32}}(?:{program_pattern})",
            clause,
        ))
        if negated_allocation:
            scoped_non_execution = bool(re.search(
                r"for (?:documentation|docs|report generation|generated files|fixtures)|"
                r"用于(?:文档|报告|生成文件|fixture)",
                clause,
            ))
            if not scoped_non_execution:
                routes.clear()
                context_allocation = False
                context_audit = False
                context_all_skill = False
                context_active_program = False
                pending_audit = False
                pending_build = False
                pending_all_skill = False
                pending_artifact = False
                pending_active_program = False
            continue

        negated_action = bool(re.match(
            r"^(?:never|do not|don't|dont|avoid)\s+(?:redesign|implement|integrate|fix|repair|refactor|"
            r"develop|build|remediate|update|upgrade|migrate|modify|change|create|improve|"
            r"patch|edit|rewrite|add|remove|delete|configure|write|apply|make)|"
            r"^(?:不要|别|不)(?:实现|集成|修复|重构|开发|更新|升级|迁移|修改|创建|"
            r"优化|编辑|编写|新增|添加|删除|移除|配置)",
            clause,
        ))
        scoped_action_constraint = bool(scoped_no_write.search(clause))
        if negated_action and not scoped_action_constraint:
            routes.discard("parallel-execution")
            routes.discard("skill-program")
            pending_build = False
            pending_all_skill = False
            if context_allocation and context_audit:
                routes.add("read-only-audit")
            continue

        allocation_signal = bool(re.search(allocation_pattern, clause))
        # An all-Skill requirement statement ("Both of those Skills need updates") carries
        # the skill-program context even though its clause opens with a noun, not a verb.
        if all_skill_signal and re.search(
            r"\b(?:need|needs|update|updates|upgrade|upgrades)\b|都要|需要|应该|须|升级", clause
        ):
            pending_all_skill = True
            all_skill_requirement = True
        read_only_constraint_signal = bool(re.search(
            r"(?:findings|results|issues|report) only(?:\s*[.,;]|$)|"
            r"(?<!do not )(?<!don't )(?<!dont )(?<!not )"
            r"only (?:report|return|list|summarize) (?:the )?(?:findings|results|issues)\b|"
            r"(?:仅|只)(?:报告|返回|列出|汇总)(?:发现|结果|问题)",
            clause,
        ))
        conditional_action = bool(
            re.match(r"^(?:if|如果)", clause)
            and re.search(
                r"(?:,|，|\bthen\b)\s*(?:please\s+)?(?:use|run|perform|start|continue|implement|"
                r"integrate|fix|repair|refactor|audit|用|让|启动|继续|实现|修复|审计)",
                clause,
            )
        )
        polite_execution_request = bool(re.match(
            r"^(?:(?:can|could|would) you(?: please| kindly| mind)?\s+|(?:might i ask (?:you )?to|feel free to|go ahead and)\s+|(?:请问)?(?:能否|可以|可否)(?:请)?\s*)"
            r"(?:use|have|put|commission|assign|deploy|dispatch|spawn|coordinate|organize|orchestrate|split|get|arrange|spin up|utilize|employ|leverage|direct|enable|allow|"
            r"ask|run|perform|conduct|do|start|continue|audit|review|scan|inspect|implement|"
            r"integrate|fix|repair|refactor|develop|build|create|update|upgrade|migrate|modify|"
            r"change|improve|patch|edit|rewrite|add|remove|delete|configure|write|apply|make|"
            r"finalize|archive|用|使用|让|通过|启动|开始|继续|审计|审阅|审查|检查|扫描|"
            r"实现|集成|修复|重构|开发|创建|更新|升级|迁移|修改|优化|编辑|编写)",
            clause,
        ))
        directive_signal = polite_execution_request or bool(re.match(
            r"^(?:(?:then|next)\s+)?(?:(?:(?:please|kindly)[\s,]+)|(?:go ahead and\s+)|(?:i (?:need|want)(?:\s+you)?(?:\s+to)?\s+)|"
            r"(?:you (?:should|must|need to)\s+))?(?:(?:not (?:only|just)|only)\s+)?"
            r"(?:use|using|with|have|let|put|commission|run|perform|conduct|do|start|continue|get|arrange|spin up|utilize|employ|leverage|direct|enable|allow|audit|review|"
            r"scan|inspect|implement|integrate|fix|repair|refactor|develop|build|create|update|upgrade|"
            r"migrate|modify|change|improve|patch|edit|rewrite|add|remove|delete|configure|write|"
            r"apply|make|finalize|archive|"
            r"assign|deploy|dispatch|spawn|ask|coordinate|organize|orchestrate|split)\b|"
            rf"^(?:(?:(?:i|we) (?:need|want)(?:\s+you)?(?:\s+to)?\s+)|(?:(?:roughly|about|around|approximately)\s+))?"
        rf"(?:(?:a\s+|an\s+|the\s+)?(?:team|group|squad|crew|batch)s?\s+of\s+)?"
        rf"(?:a\s+|an\s+|the\s+)?(?:{english_cardinality})(?:\s+of)?[- ](?:sub[- ]?)?(?:agents?|bots?|workers?|runners?)\b|"
        rf"^(?:(?:a\s+|an\s+|the\s+)?(?:team|group|squad|crew|batch)s?\s+of\s+)?(?:agents|bots|workers|runners)\b|"
            r"^(?:请|麻烦|拜托|劳驾)?(?:然后|随后|接着)?(?:多(?:个|名|位)?\s*agent|"
            r"(?:[一二两三四五六七八九十百千余]{1,4}|十几|几十|数百|数十|几百|上百|十余|[一二两三四五六七八九十百]+来|[一两二三四五六七八九十]{1,2}打|一些|若干|几[个名]|所有|全部|(?:一[组批]|两[组队]|三[组队]|全[组队]|整组))(?:个|名|号|位)?\s*agent(?:\s*们|\s*(?:团队|组|群))?)|"
            r"^(?:请|麻烦|拜托|劳驾)?(?:然后|随后|接着)?(?:用|使用|让|通过|派|安排|协调|组织|调度|调|指派|抽调|"
            r"启动|开始|继续|审计|"
            r"检查|实施|实现|集成|修复|创建|更新|升级|迁移|修改|优化|编辑|编写|"
            r"新增|添加|删除|移除|配置)|"
            r"^(?:请|麻烦|拜托|劳驾).{0,24}(?:审计|检查|审阅|审查|排查|巡查|体检|巡检|梳理|通读|开发|实现|修复|重构|优化|创建|更新)|"
            r"^(?:请|麻烦)?把.{0,48}(?:拆给|过一遍|审计|检查|开发|实现|修复|重构|优化|创建|更新)|"
            r"^对.{0,48}(?:做|进行)(?:全量|全面)?(?:审计|检查|扫描)|"
            r"^(?:全量检查|全量审计|全面扫描)",
            clause,
        )) or conditional_action or read_only_constraint_signal or (
            active_program_signal and artifact_signal and bool(re.search(
            r"\b(?:create|update|write|generate|finalize|archive)\b|创建|更新|编写|生成|归档|定稿",
            clause,
        )))

        conceptual = not polite_execution_request and bool(re.match(
            r"^(?:should|can|could|would) (?:we|you|i)\b|^(?:is|are) it\b|"
            r"^(?:what|how|why|when|where|who)\b|"
            r"^(?:for|in) .{0,96},\s*(?:what|how|why|when|where|who|tell me|explain|describe)\b|"
            r"^(?:for|in) .{0,96}\b(?:what|how|why|when|where|who|tell me|explain|describe)\b|"
            r"^(?:can|could|would) you (?:explain|tell|describe)|^(?:tell me|explain|describe)|"
            r"^(?:请问|什么|如何|为什么|何时|哪里|谁|解释|说明)|"
            r"^.{0,64}[，,](?:请问)?(?:什么|如何|为什么|何时|哪里|谁)",
            clause,
        ))
        example_or_hypothetical = bool(re.search(
            r"^(?:for example|as an example|in (?:this|a) example|this is only an example|"
            r"suppose|imagine|hypothetically|in a hypothetical|what if|例如|举例|假设|假如|设想)|"
            r"\b(?:a hypothetical|hypothetical example)\b",
            clause,
        ))
        if conceptual or example_or_hypothetical:
            continue
        if re.match(r"^(?:if|如果)", clause) and not conditional_action:
            continue

        engineering_status = bool(re.search(
            r"http\s+status|status\s+(?:code|handling|endpoint)|状态码|http\s*状态",
            clause,
        ))
        status_query = not engineering_status and bool(re.search(
            r"进度|还有多久|需要多久|剩余时间|完成了多少|现在完成|progress|how long|"
            r"status update|give me the status|provide (?:a )?status|report (?:the )?status|"
            r"give me an update|update me on|what(?:'s| is) happening",
            clause,
        ))
        immediate_work = bool(re.search(
            rf"(?:use|have|let|put|commission|assign|deploy|ask) (?:a )?(?:team of )?(?:{program_pattern})\s+"
            r"(?:to\s+)?(?:audit|review|scan|inspect|inspection|implement|integrate|fix|repair|refactor|develop|build|remediate|conduct)|"
            rf"(?:{program_pattern})\s+(?:to\s+)?(?:audit|review|scan|inspect|inspection|implement|integrate|fix|"
            r"repair|refactor|develop|build|remediate|conduct)",
            clause,
        )) or (
            directive_signal
            and (
                build_signal
                or bool(re.match(r"^(?:please\s+)?(?:continue|audit|review|scan)\b", clause))
                or bool(re.match(r"^(?:请|麻烦)?(?:继续|审计|检查)", clause))
            )
        )
        if status_query and not immediate_work:
            continue

        clause_no_write = global_no_write or read_only_constraint_signal or bool(re.search(
            r"(?:in|as) read[- ]only mode|read[- ]only mode|"
            r"(?:keep|remain|run|perform|conduct|audit).{0,20}read[- ]only|"
            r"(?:以|按).{0,8}只读(?:模式|方式)|只读模式",
            clause,
        ))

        one_skill_signal = bool(re.search(
            r"\b(?:the|this|that|our|one|single|a|an|[a-z0-9-]+) skill\b"
            r"(?!\s+(?:registry|router|catalog|system|platform|framework|runtime|package))|"
            r"\b(?:skill-[a-z0-9-]+|[a-z0-9-]+-skill)\b|"
            r"one specific skill|一个\s*skill|单个\s*skill|这个\s*skill|该\s*skill|此\s*skill",
            clause,
        )) or len(dollar_skill_targets) == 1
        neighboring_skills_signal = bool(re.search(
            r"\b[a-z0-9-]+\s+(?:and|,)\s+[a-z0-9-]+\s+skills\b|"
            r"\b[a-z0-9-]+\s+skills?\s+(?:and|plus|alongside|along with|together with|as well as|in addition to|,)\s+"
            r"[a-z0-9-]+\s+skills?\b",
            clause,
        )) and not explicit_named_skill_pair
        generic_single_target = bool(re.search(
            r"单文件|(?<!同)一个文件|这一个文件|这个文件|单个函数|一个函数|这个函数|"
            r"one[- ]file|single[- ]file|this file|one function|single function|this function|"
            r"one class|single class|this class|一个类|这个类|单个类",
            clause,
        ))
        file_targets = set(re.findall(
            r"(?:src|lib|tests?)/[^\s,;]+|"
            r"\b[^\s/,;]+\.(?:js|mjs|cjs|ts|tsx|py|rs|go|c|cc|cpp|cxx|h|hpp|cs|"
            r"java|kt|kts|swift|rb|php|scala|lua|dart|sh|ps1|json|md|ya?ml|toml|xml|gradle|"
            r"ini|conf|txt|sql|css|html?|vue|svelte|jsx|sol|zig|ex|exs|erl|hrl|elm|clj|cljs|"
            r"fs|fsx|nim|astro)\b",
            clause,
        ))
        file_targets.update(re.findall(r"(?<![\w/_-])\.[a-z0-9][a-z0-9._-]*\b", clause))
        file_targets.update(re.findall(
            r"\b(?:dockerfile|makefile|rakefile|gemfile|procfile|license|notice|readme)\b(?!\.)",
            clause,
        ))
        generic_file_targets = re.findall(
            r"(?<!\S)[^\s/,;]+\.[a-z0-9][a-z0-9_-]*(?=$|[\s,;])",
            clause,
        )
        file_targets.update(
            token for token in generic_file_targets
            if not re.fullmatch(r"[^@\s]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", token)
            and not re.fullmatch(r"(?:v?\d+(?:\.\d+)+|\d+(?:\.\d+)+)", token)
            and not re.fullmatch(
            r"(?:[a-z0-9-]+\.)+(?:com|org|net|io|dev|tech|app|site|online|local|internal|localhost|co|uk|cn|ai|edu|gov|xyz|info|biz)",
                token,
            )
            and not re.search(
                rf"(?<!\S){re.escape(token)}\s+(?:authentication|authorization|endpoint|domain|host|hostname|url|dns|api)\b",
                clause,
            )
        )
        single_target = generic_single_target or len(file_targets) == 1
        broad_scope = bool(
            audit_signal
            or all_skill_signal
            or re.search(r"跨模块|整个(?:代码库|仓库|项目)|cross-module|across modules|"
                         r"repository-wide|project-wide|"
                         r"(?:full|complete|comprehensive|entire|whole)\s*(?:repository|repo|codebase|project|代码库|仓库|项目)|"
                         r"(?:repository|repo|codebase|project|代码库|仓库|项目)\s*(?:wide|范围|级)", clause)
        )
        if not audit_signal and broad_scope and re.search(
            r"\b(?:audit|review|scan|inspect|inspection)\b|审计|审阅|审查|扫描|检查", clause
        ):
            audit_signal = True
        narrow_target = ((one_skill_signal or neighboring_skills_signal) and not all_skill_signal) or (
            single_target and not broad_scope
        )

        context_intro = active_program_signal and bool(re.match(
            r"^(?:for|in|this|our|the active|active|current|ongoing|这次|当前|本次)",
            clause,
        ))
        if allocation_signal and not (directive_signal or context_intro or all_skill_requirement):
            continue

        if read_only_constraint_signal and context_allocation:
            routes.discard("parallel-execution")
            routes.discard("skill-program")

        if allocation_signal:
            audit_signal = audit_signal or pending_audit
            build_signal = build_signal or pending_build
            all_skill_signal = all_skill_signal or pending_all_skill
            artifact_signal = artifact_signal or pending_artifact
            active_program_signal = active_program_signal or pending_active_program
            pending_audit = False
            pending_build = False
            pending_all_skill = False
            pending_artifact = False
            pending_active_program = False

        if not allocation_signal:
            if not (directive_signal and context_allocation):
                if directive_signal:
                    pending_audit = audit_signal
                    pending_build = build_signal
                    pending_all_skill = all_skill_signal
                    pending_artifact = artifact_signal
                    pending_active_program = active_program_signal
                continue
            if narrow_target:
                pending_build = False
                pending_all_skill = False
                pending_artifact = False
                continue
            if all_skill_signal or context_all_skill:
                if clause_no_write:
                    if audit_signal or context_audit:
                        routes.add("read-only-audit")
                else:
                    routes.add("skill-program")
            elif audit_signal or context_audit:
                routes.add(
                    "parallel-execution"
                    if build_signal and not clause_no_write
                    else "read-only-audit"
                )
            elif build_signal and not clause_no_write:
                routes.add("parallel-execution")
            elif artifact_signal and context_active_program:
                routes.add("artifact-management")
            continue
        if narrow_target:
            continue

        context_allocation = True
        context_audit = audit_signal
        context_all_skill = all_skill_signal
        context_active_program = active_program_signal

        if all_skill_signal:
            if clause_no_write:
                if audit_signal:
                    routes.add("read-only-audit")
            else:
                routes.add("skill-program")
        elif audit_signal:
            routes.add(
                "parallel-execution"
                if build_signal and not clause_no_write
                else "read-only-audit"
            )
        elif build_signal and not clause_no_write:
            routes.add("parallel-execution")
        elif artifact_signal and active_program_signal:
            routes.add("artifact-management")

    for route in ("skill-program", "parallel-execution", "read-only-audit", "artifact-management"):
        if route in routes:
            return True, route
    return False, "none"


def parse_frontmatter(text: str) -> tuple[list[str], str]:
    if not text.startswith("---\n"):
        return [], text
    marker = text.find("\n---\n", 4)
    if marker < 0:
        return [], text
    block = text[4:marker]
    keys = [
        match.group(1)
        for line in block.splitlines()
        if (match := re.match(r"^([a-z][a-z0-9_-]*):", line))
    ]
    return keys, text[marker + 5 :]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load_cases(path: Path, errors: list[str]) -> list[dict[str, object]]:
    cases: list[dict[str, object]] = []
    seen: set[str] = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError:
            errors.append(f"case-json-invalid:{line_number}")
            continue
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id or case_id in seen:
            errors.append(f"case-id-invalid:{line_number}")
            continue
        seen.add(case_id)
        cases.append(case)
    return cases


def routing_metrics(
    cases: list[dict[str, object]], split_names: tuple[str, ...] = ("dev", "test")
) -> dict[str, object]:
    splits: dict[str, dict[str, object]] = {}
    for split in split_names:
        selected = [case for case in cases if case.get("split") == split]
        positives = [case for case in selected if case.get("expectedInvocation") is True]
        negatives = [case for case in selected if case.get("expectedInvocation") is False]
        splits[split] = {
            "total": len(selected),
            "positive": len(positives),
            "negative": len(negatives),
            "languages": sorted({str(case.get("language")) for case in selected}),
            "routes": sorted({str(case.get("expectedRoute")) for case in positives}),
        }
    return {"total": len(cases), "splits": splits}


def validate(root: Path, peer: Path | None) -> list[str]:
    errors: list[str] = []
    skill_path = root / "SKILL.md"
    if not skill_path.is_file():
        return ["skill-missing"]
    skill_text = skill_path.read_text(encoding="utf-8")
    frontmatter_keys, body = parse_frontmatter(skill_text)
    if frontmatter_keys != ["name", "description"]:
        errors.append("frontmatter-keys-invalid")
    expected_frontmatter = (
        "---\n"
        "name: multi-agent-shiniyaya\n"
        f'description: "{EXPECTED_DESCRIPTION}"\n'
        "---\n"
    )
    if not skill_text.startswith(expected_frontmatter):
        errors.append("frontmatter-policy-mismatch")
    if len(body.splitlines()) > 180:
        errors.append("skill-body-too-long")
    if "hashes only when the user requested one or an active program already requires one" not in body:
        errors.append("handoff-authority-condition-missing")
    frontmatter = skill_text.split("---", 2)[1] if skill_text.startswith("---") else ""
    for forbidden in ("继续优化", "progress report", "生成docx", "导出docx"):
        if forbidden.lower() in frontmatter.lower():
            errors.append(f"description-trigger-too-broad:{forbidden}")
    for required in ("多 Agent", "全量代码审计", "所有 Skill", "worktrees"):
        if required.lower() not in frontmatter.lower():
            errors.append(f"description-intent-missing:{required}")

    required_skill_links = (
        "references/architecture-first-change-control.md",
        "references/execution-routes.md",
        "references/agent-prompt-template.md",
        "references/routing-held-out-cases.v1.jsonl",
        "references/verification-protocol.md",
        "references/skill-upgrade-protocol.md",
    )
    for relative in required_skill_links:
        if relative not in skill_text:
            errors.append(f"skill-reference-missing:{relative}")
        if not (root / relative).is_file():
            errors.append(f"reference-file-missing:{relative}")

    architecture_path = root / "references/architecture-first-change-control.md"
    if architecture_path.is_file():
        architecture_text = architecture_path.read_text(encoding="utf-8")
        for token in (
            "module -> function -> caller",
            "shared mutable state",
            "negative invariants",
            "problem -> root cause -> file/function -> risk -> test",
            "smallest reproducer",
            "offline",
        ):
            if token not in architecture_text:
                errors.append(f"architecture-contract-missing:{token}")

    routes_path = root / "references/execution-routes.md"
    if routes_path.is_file():
        routes_text = routes_path.read_text(encoding="utf-8")
        for route in sorted(ALLOWED_ROUTES - {"none"}):
            if f"`{route}`" not in routes_text:
                errors.append(f"route-missing:{route}")
        for token in ("latest user instruction", "independent worktree", "sole orchestration owner"):
            if token not in routes_text:
                errors.append(f"execution-contract-missing:{token}")

    reference_requirements = {
        "references/agent-prompt-template.md": (
            "mode: read-only | writer",
            "problem -> root cause -> file/function -> risk -> test",
            "changed_files:",
        ),
        "references/batch-size-formula.md": (
            "available_agent_slots_after_controller",
            "Same-directory helpers",
            "controller slot",
        ),
        "references/verification-protocol.md": (
            "## 1. Unit Gate",
            "## 3. Candidate Gate",
            "retain every earlier failing run",
        ),
        "references/skill-upgrade-protocol.md": (
            "never starts automatically",
            "coordinated multi-agent or cross-Skill",
            "A one-Skill edit uses the narrower skill-creator workflow",
            "Static reference-policy cases do not prove model invocation",
            "official `skill-creator`",
        ),
        "references/plan-creation-template.md": (
            "mode: read-only | writer",
            "independent worktree",
            "controller alone",
        ),
        "references/docx-structure.md": (
            "only when the user asks",
            "install packages automatically",
            "external relationships",
        ),
    }
    legacy_tokens = (
        "~/.claude/",
        "batch_size = max(1, min(16",
        "MEMORY_INTEGRITY_PASS",
        "自动启动本升级协议",
        "git stash",
        "至少 5 个新 Bug",
        "Phase 0-8",
    )
    for relative, tokens in reference_requirements.items():
        path = root / relative
        if not path.is_file():
            errors.append(f"reference-file-missing:{relative}")
            continue
        text = path.read_text(encoding="utf-8")
        for token in tokens:
            if token not in text:
                errors.append(f"reference-contract-missing:{relative}:{token}")
        for token in legacy_tokens:
            if token in text:
                errors.append(f"legacy-reference-conflict:{relative}:{token}")

    openai_path = root / "agents/openai.yaml"
    if not openai_path.is_file():
        errors.append("openai-metadata-missing")
    elif yaml is None:
        errors.append("openai-metadata-parser-unavailable")
    else:
        openai_text = openai_path.read_text(encoding="utf-8")
        try:
            openai_metadata = yaml.safe_load(openai_text)
        except yaml.YAMLError:
            errors.append("openai-metadata-yaml-invalid")
        else:
            expected_interface = {
                "display_name": "Multi-Agent Shiniyaya",
                "short_description": "编排架构优先、隔离写入且可验证的多 Agent 工程任务",
                "default_prompt": (
                    "Use $multi-agent-shiniyaya to plan and execute this explicit multi-agent "
                    "engineering program with architecture-first evidence and isolated ownership."
                ),
            }
            if openai_metadata != {"interface": expected_interface}:
                errors.append("openai-metadata-contract-mismatch")

    case_path = root / "references/routing-evaluation-cases.jsonl"
    if not case_path.is_file():
        errors.append("evaluation-cases-missing")
    else:
        cases = load_cases(case_path, errors)
        split_counts = {"dev": 0, "test": 0}
        for case in cases:
            split = case.get("split")
            route = case.get("expectedRoute")
            prompt = case.get("prompt")
            expected = case.get("expectedInvocation")
            if split not in split_counts:
                errors.append(f"case-split-invalid:{case.get('id')}")
                continue
            split_counts[str(split)] += 1
            if (route not in ALLOWED_ROUTES or not isinstance(prompt, str) or
                    not isinstance(expected, bool) or
                    not isinstance(case.get("architectureFirst"), bool) or
                    case.get("language") not in {"zh", "en"}):
                errors.append(f"case-shape-invalid:{case.get('id')}")
                continue
            actual_invocation, actual_route = classify_prompt(prompt)
            if (actual_invocation, actual_route) != (expected, route):
                errors.append(f"case-decision-mismatch:{case.get('id')}:{actual_route}")
            expected_architecture = route not in {"none", "artifact-management"}
            if case.get("architectureFirst") is not expected_architecture:
                errors.append(f"case-architecture-mismatch:{case.get('id')}")
        if min(split_counts.values()) < 8:
            errors.append("evaluation-split-too-small")
        metrics = routing_metrics(cases)
        for split, values in metrics["splits"].items():
            if values["positive"] < 4 or values["negative"] < 4:
                errors.append(f"evaluation-balance-invalid:{split}")
            if values["languages"] != ["en", "zh"]:
                errors.append(f"evaluation-language-coverage-invalid:{split}")
            if split == "test" and values["routes"] != sorted(ALLOWED_ROUTES - {"none"}):
                errors.append("evaluation-route-coverage-invalid:test")

    held_out_path = root / "references/routing-held-out-cases.v1.jsonl"
    if not held_out_path.is_file():
        errors.append("held-out-cases-missing")
    else:
        if sha256(held_out_path) != FROZEN_HELD_OUT_SHA256:
            errors.append("held-out-cases-drift")
        held_out_cases = load_cases(held_out_path, errors)
        for case in held_out_cases:
            case_id = case.get("id")
            route = case.get("expectedRoute")
            prompt = case.get("prompt")
            expected = case.get("expectedInvocation")
            if (case.get("split") != "heldout" or route not in ALLOWED_ROUTES or
                    not isinstance(prompt, str) or not isinstance(expected, bool) or
                    not isinstance(case.get("architectureFirst"), bool) or
                    case.get("language") not in {"zh", "en"}):
                errors.append(f"held-out-case-shape-invalid:{case_id}")
                continue
            actual_invocation, actual_route = classify_prompt(prompt)
            if (actual_invocation, actual_route) != (expected, route):
                errors.append(f"held-out-decision-mismatch:{case_id}:{actual_route}")
            expected_architecture = route not in {"none", "artifact-management"}
            if case.get("architectureFirst") is not expected_architecture:
                errors.append(f"held-out-architecture-mismatch:{case_id}")
        held_out_metrics = routing_metrics(held_out_cases, ("heldout",))["splits"]["heldout"]
        if held_out_metrics["positive"] < 4 or held_out_metrics["negative"] < 4:
            errors.append("held-out-balance-invalid")
        if held_out_metrics["languages"] != ["en", "zh"]:
            errors.append("held-out-language-coverage-invalid")
        if held_out_metrics["routes"] != sorted(ALLOWED_ROUTES - {"none"}):
            errors.append("held-out-route-coverage-invalid")

    package_files = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }
    for relative in sorted(set(MANAGED_RELATIVE_PATHS) - package_files):
        errors.append(f"package-file-missing:{relative}")
    for relative in sorted(package_files - set(MANAGED_RELATIVE_PATHS)):
        errors.append(f"package-file-unexpected:{relative}")

    if peer is not None:
        peer_package_files = {
            path.relative_to(peer).as_posix()
            for path in peer.rglob("*")
            if path.is_file()
        }
        for relative in sorted(set(MANAGED_RELATIVE_PATHS) - peer_package_files):
            errors.append(f"peer-package-file-missing:{relative}")
        for relative in sorted(peer_package_files - set(MANAGED_RELATIVE_PATHS)):
            errors.append(f"peer-package-file-unexpected:{relative}")
        for relative in MANAGED_RELATIVE_PATHS:
            left = root / relative
            right = peer / relative
            if not left.is_file() or not right.is_file():
                errors.append(f"peer-file-missing:{relative}")
            elif sha256(left) != sha256(right):
                errors.append(f"peer-drift:{relative}")
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("skill_root", type=Path)
    parser.add_argument("--peer", type=Path)
    args = parser.parse_args()
    root = args.skill_root.resolve()
    errors = validate(root, args.peer.resolve() if args.peer else None)
    case_path = root / "references/routing-evaluation-cases.jsonl"
    held_out_path = root / "references/routing-held-out-cases.v1.jsonl"
    metric_errors: list[str] = []
    cases = load_cases(case_path, metric_errors) if case_path.is_file() else []
    held_out_cases = load_cases(held_out_path, metric_errors) if held_out_path.is_file() else []
    print(json.dumps({
        "passed": not errors,
        "errors": errors,
        "referencePolicyMetrics": routing_metrics(cases),
        "heldOutPolicyMetrics": routing_metrics(held_out_cases, ("heldout",)),
        "heldOutSha256": sha256(held_out_path) if held_out_path.is_file() else None,
        "evidenceScope": "static-reference-policy-only",
        "modelInvocationTested": False,
    }, ensure_ascii=False, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
