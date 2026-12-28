---
title: Lessons from auditing our checks
description: General lessons from audits of the quality checks in several repositories: one tool called with different flags, checks that only run as commit hooks, copies that drift, and gates that miss code.
---

# Lessons from auditing our checks

In December 2026 we audited every quality check in four other repositories, and earlier in the year we kept a record of what went wrong in miri-py's own gates. The same few failures came up again and again. This page states them as general lessons.

{% call status() %}
**Where these come from.** The cross-repository audit was done by four read-only agents, one per repository, which read every hook, make target, CI step and baseline file without running anything. Its counts come from reading files. The miri-py examples come from the comments its own config files keep next to each gate. Both audits are internal. This page carries over their lessons and leaves out the names.
{% endcall %}

## 1. One tool, scored several ways

The most common failure was a single tool called from three places with three sets of flags. The commit hook, the CI wrapper script and the local regression script each typed their own options for that tool. Those options differed in scope, in baseline, in an enforcement date and in the paths scanned. On one day the commit hook blocked a docstring regression in a tree that the regression script called clean. The shared configuration file even held an enforcement date that no caller read.

{% call figure(372,
     title="One tool called three ways, and one command called the same way",
     desc="Top half, before: a commit hook, a CI script and a regression script each pass their own flags to the same tool, and each reads only part of the config file, so the same tree passes one caller and fails another. Bottom half, after: the commit hook, make audits and CI run one command with no flags of their own, and that command reads the whole config file, so every caller gives the same verdict.",
     caption="Sharing a tool is half the fix. The callers also have to share one command and read their settings from one config file.") %}
{{ note(16, 22, "Before: three callers, three sets of flags", "area") }}
{{ line("rules", "M170 62H420l32 32H540") }}
{{ label(150, 67, "commit hook", align="end") }}
{{ note(192, 51, "blocks at +1", "muted") }}
{{ stop(170, 62) }}
{{ line("types", "M170 110H420H540") }}
{{ label(150, 115, "CI script", align="end") }}
{{ note(192, 99, "warns to +5", "muted") }}
{{ stop(170, 110) }}
{{ line("release", "M170 158H420l32 -32H540") }}
{{ label(150, 163, "regression script", align="end") }}
{{ note(192, 147, "pooled, no date", "muted") }}
{{ stop(170, 158) }}
{{ stop(540, 94, lines=3) }}
{{ label(564, 104, "One tool", ["one tree passes one caller", "and fails another"], align="start") }}
<path class="map-axis" d="M16 188H720"/>
{{ note(16, 216, "After: one command, one config", "area") }}
{{ line("tests", "M170 256H420l32 32H540") }}
{{ label(150, 261, "commit hook", align="end") }}
{{ stop(170, 256) }}
{{ line("tests", "M170 304H420H540") }}
{{ label(150, 309, "make audits", align="end") }}
{{ stop(170, 304) }}
{{ line("tests", "M170 352H420l32 -32H540") }}
{{ label(150, 357, "CI", align="end") }}
{{ stop(170, 352) }}
{{ stop(540, 288, lines=3) }}
{{ label(564, 298, "house-rules check", ["reads all of", "house-rules.toml"], align="start") }}
{% endcall %}

**The lesson:** keep one implementation, one invocation and one config file per check. A caller passes no flags of its own, and every setting lives in the file the tool reads. miri-py's `house-rules check` follows this lesson and takes its paths, exemptions and ceilings from `house-rules.toml` alone. Its commit hook calls `make audits`, and the comment on that target says the workflow wins when the two disagree. A test fails when the Stop hook's isinstance ceiling differs from CI's.

## 2. A check that runs only as a commit hook can be skipped

Across the four repositories, the audit found about 30 checks that ran only as commit hooks and had no CI step. A hook is skipped by `--no-verify`, by a `SKIP=` variable, by a clone that never installed the hooks and by an edit made on the web. Among the hook-only checks were the newest ratchets, the ones that had just been tightened.

miri-py had its own version of this. Until December 23, 2026 its commit-hook config had drifted from CI and was not installed in the clone where most commits were made. Its lint hook passed its own ignore list, switching off five rule classes that the project config enforced, and mypy sat commented out long after its error count reached zero.

**The lesson:** CI repeats every check that matters. The earlier copies exist for speed, and a check is real only once CI runs it.

## 3. Copies drift

Shared scripts had been copied between repositories and then edited in place. One regression script existed in four copies, and all four differed. A baseline-config reader had three identical copies and one fork, in a repository whose own config said the copies were kept identical on purpose. A shared library already had a reader for the same file, and none of the copies used it.

**The lesson:** ship a shared check as a versioned package, and pin each repository to a release. house-rules is built that way: one wheel holds the runner and its rules, and a repository installs it from a tag. Before house-rules, miri-py kept one script per audit. Each script had its own parser and its own copy in the agent hook. Moving to the runner deleted five of those scripts, and a test fails if any of them comes back.

## 4. Gates miss code they were meant to cover

A gate's scope is usually written once, when the code it covers sits in one folder. Several gates in the audit had stopped covering what they claimed. In one repository, six tools never scanned a folder of plugins that the product loads at run time. In another, a hook's file filter named a directory that had held no files for over a year. The code had moved, and commits to it skipped the hook. A multi-line exclude pattern, missing the flag that allows line breaks, was read as one literal string and matched none of thousands of files.

miri-py made the same mistake. Every gate was scoped to `src/`, so a second source tree, `miri-framework/src/`, was checked by nothing but its own tests for nine releases. When mypy was finally pointed at it, the tree held 21 errors nobody had seen. miri-py had also excluded its test folder from Ruff, and that exclusion hid two tests that never ran because a later test of the same name replaced each one.

**The lesson:** when a new folder arrives, revisit every gate's scope. A test that counts what a gate scans catches the gap sooner than a reader does.

## 5. A rule nobody checks is a wish

Between 19 and 37 rule documents in each audited repository had no check behind them. Some were reference notes, and some were real rules that agents and people were expected to follow by memory.

miri-py limits the length of a file, and the team chose 700 lines. That limit was written in `CLAUDE.md` for months before anything measured it, and two files drifted to 722 and 713 lines. The comment on the audit script now reads: "A cap that is not measured is a preference."

**The lesson:** each written rule either gets a check or is marked as a convention. This site tags every pattern one way or the other for that reason.

## 6. A finding seen twice becomes a check

Review findings repeat when the standard lives only in a document or a skill. The release proposal turned this into a principle: fix a finding the first time, and write the check that stops a third the second time. miri-py's check-id audit exists because two check ids matched nothing for as long as they existed, and its local house rule `outcome-status-compare` exists because the same comparison kept coming back after the type sweep removed it.

## 7. Compute numbers; never type them

Any number a person or an agent has to remember to update goes stale. In one audited repository, a plan's progress percentage, typed by hand, still read 39 per cent weeks later. In miri-py's CI, a printed line kept stating old dogfood scores for several commits after the pins moved, because a print cannot fail. The line now prints from the pinned values themselves.

## 8. Agreement between agents is no evidence

Two agents that agree prove nothing on their own. An agent's objection should cite a file and a line in the objector's own repository. We use a [`/falsify`](../skills/falsify/index.html) command for claims that matter: a fresh agent tries to disprove the claim, and the agent that wrote the claim is never the one to attack it. A falsify pass on the release proposal refuted two of its eleven claim groups and found six more only partly correct.

## 9. A hook gives way, and CI does not

An agent hook that blocks on its own errors stops work for no reason. house-rules' hooks therefore exit 0 on anything they cannot judge, such as input that is not the hook's JSON or a settings file that does not parse. CI treats the same kind of error as exit 2 and a red job.

## 10. Compare a new rule with the checker it replaces

Pattern rules can be wrong without anyone noticing. In a trial that rewrote five existing checkers as ast-grep rules, two of the drafts were faulty: one raised 3 false alarms and one missed 509 cases. Running each draft beside the checker it replaced exposed both. For the other checks, the counts matched line for line.

## 11. The same tool, configured differently, gives numbers nobody can compare

The audited repositories ran the same linter with a line length of 120 in one and 90 in the others. They failed a dependency audit at different severities, and pinned different versions of shared tools. Because of those differences, a count from one repository meant nothing in another. Shared rules, shared versions and shared settings come first; only then can a team compare repositories.

## 12. The release gate cannot be a subset of CI

miri-py's 0.9.0 was tagged while `main` was behind the tag. CI never saw the tagged commit, and a consumer installed the artifact before anyone noticed. The release workflow now refuses to build until CI has passed on the exact commit the tag names.

## 13. Fix a false alarm in the rule

The house rule `record-spill` flags a call that passes two fields of one record as separate arguments. wayfinder reported a false alarm on `make_archive(..., root_dir=out.parent, base_dir=out.name)`. The two values are parts of a path, and the function needs them apart.

An ignore comment would have silenced that one line and left the same alarm waiting in every other repository. house-rules 0.2.0 changed the rule: it now skips a pair when both fields are path parts. We ran the old and the new rule on the same two calls. The old one flagged the archive call and a real spill, `Person(p.name, p.age)`. The new one flags only `Person`.

**The lesson:** correct the rule, and add the false alarm to its tests as code it must leave alone. Then check that the rule still finds a real case. Keep ignore comments for a line that breaks the rule on purpose.

## 14. Ask a tool something you already know

Serena, the server we use to find code by symbol, leaves callers out when its language server cannot resolve the installed packages. It reports no error, so a wrong answer looks the same as "nothing calls this".

**The lesson:** before trusting a tool's "nothing found", ask it for something you know is there. miri-py's [Serena setup](../mcp/serena/index.html#prove-it-first) does this, and turns its hooks on only after the right answer.

## 15. Two errors also match

We built 144 documents before and after a refactor and compared them byte for byte. The first run matched, because both versions had failed with the same error.

**The lesson:** check that the recorded runs succeeded before you trust a match. Then break something on purpose and see the comparison fail. In the next refactor, one broken marker changed 726 of 1,514 outputs.

## Further reading

Lilian Weng's [Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/) (July 2026) describes a harness as "the system surrounding a base model" that runs its tools, manages its context and evaluates results. Two of the article's patterns match what we do. The first pattern keeps durable state in files instead of in the agent's context. The second runs subagents in parallel and stores their outputs as files and status records so that the parent can recover after an interruption. The guardrails on this site make the evaluation part of that harness deterministic.

{% call sources() %}
Two internal write-ups, a checks audit across four repositories and a release coordination proposal, both dated December 22, 2026; and an internal proposal for ast-grep house rules, dated December 23, 2026
`.pre-commit-config.yaml` (header), `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `pyproject.toml` (`[tool.ruff.lint.per-file-ignores]`)
`make/test.mk`, `house-rules.toml`, `tests/unit/test_house_rules_gate.py`, `scripts/file_size_audit.py`, `.claude/commands/falsify.md`
`house-rules/CHANGELOG.md` (0.1.2 and 0.2.0), `house-rules/src/house_rules/rules/record-spill.yml` at tags `house-rules-v0.1.2` and `house-rules-v0.2.0`, both run on December 26, 2026
`docs/project/serena/plan.md`, on a branch, December 27, 2026
`docs/project/house-rules/explained.md`, sections 2 and 5 (at commit `58d07bd`)
Lilian Weng, [Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/), Lil'Log, July 4, 2026
{% endcall %}
