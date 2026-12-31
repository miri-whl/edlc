---
title: house-rules: ast-grep rules held at a ceiling
description: How house-rules turns ast-grep rules into a gate with per-rule ceilings that only fall. Covers the twelve rules miri-py runs, the hooks, CI and adoption in another repo.
---

# house-rules: ast-grep rules held at a ceiling

house-rules is a small runner around ast-grep. It turns a folder of YAML rules into a gate. It counts what each rule finds and holds each count at a ceiling that may only fall. Its verdict is the same after an agent's edit, at a commit and in CI.

{% call status() %}
{{ tag("runs") }} Measured on December 30, 2026. The latest release is house-rules 0.3.0, which pins ast-grep 0.51.4. miri-py runs the newer code on its `main` branch. miri-py, arghos and wayfinder each have a `house-rules.toml`.
{% endcall %}

## The rules and the patterns { #rules-and-patterns }

{% call cards() %}
[Python](python/index.html)<br>The nine rules that ship with house-rules. Each has a page with the bug it stops drawn out, examples and the fix.
[Patterns](patterns/index.html)<br>The code patterns we hold enterprise Python to, and what enforces each one: a house rule, a test or a reviewer.
{% endcall %}

## What it adds to ast-grep

ast-grep finds code by its structure and prints every match. It has no idea of a baseline, a rule version or a pull request's base. house-rules adds those and little else:

- a **ceiling** per rule, recorded in `house-rules.toml`, so a repository can adopt a rule its old code breaks;
- a **revision** per rule, so a release that makes a rule find more cannot fail every open pull request without a record of why;
- a **scope**: the paths to scan, globs to exclude, rules turned off and files exempt from one rule;
- an **ignore-comment policy**, under which a suppressed finding is still listed and a bare ignore that names no rule fails the check;
- **`--base`**, which marks on a pull request only the findings the target branch lacks;
- two **agent hooks**, one after each edit and one at the end of each turn, wired for Claude Code today.

Before house-rules, miri-py kept one Python script per audit, each with its own parser, its own ceiling and its own copy inside the agent hook. Moving to the runner deleted five scripts, and `tests/unit/test_house_rules_gate.py` fails if any of them comes back.

## The commands

{% call table("Command", "What it does") %}
`house-rules check` | Scans, judges each rule against its ceiling and exits 1 on a failure. `--format github` writes annotations for a pull request, and `--format json` lists every finding counted and every one an ignore comment hid. `--all` lists every counted finding by file and line.
`house-rules baseline <rule>` | Records today's count and revision as the rule's ceiling.
`house-rules rules` | Lists every rule with its origin, state, ceiling, count and revision.
`house-rules rules <id>` | Prints one rule's page: why it exists, what it flags and how to fix a finding.
`house-rules config` | Writes the merged ast-grep config, for one-off searches while shaping a pattern.
`house-rules hook edit|stop` | The two agent hooks, which read Claude Code's event format.
{% endcall %}

This is `house-rules rules` on miri-py, run on December 30, 2026:

```
RULE                       ORIGIN   STATE  CEILING  COUNT  REVISION
any-in-annotation          shipped  on     1        1      1
bare-container-annotation  shipped  on     0        0      1
enum-no-str-alias          shipped  on     0        0      1
isinstance-shape-test      shipped  on     0        0      1
nested-if-in-loop          shipped  on     0        0      1
raw-json-dict              shipped  on     0        0      1
record-spill               shipped  on     0        0      1
state-compare              shipped  on     0        0      1
state-write                shipped  on     0        0      1
tuple-record               shipped  on     91       91     1
complex-function           shipped  on     0        0      1
outcome-status-compare     local    on     0        0      1
```

Four days earlier, `isinstance-shape-test` stood at 108 and `record-spill` at 72. Both are now at 0.

Nine of these rules are in release 0.3.0. `tuple-record` and `complex-function` come in the [next release](python/index.html#next-release). miri-py adds one rule of its own from `.house-rules/rules/`. miri-py kept that rule when `state-compare` arrived, because it also catches a bare name compared with `OutcomeStatus`. It is also the repository's working example of a local rule. Each rule exists because a type checker reports success on the code it flags.

Release 0.3.0 added two more groups of commands, each behind an optional extra. `house-rules serena` sets up the Serena MCP server and the hooks around it. `house-rules refactor` lists the uses of a name, shows a class's family tree and moves a file. The [Serena page](../../mcp/serena/index.html) describes both.

## Inside one check

{% call figure(204,
     title="The six steps of one house-rules check",
     desc="Six stations from left to right: read house-rules.toml; build the rule set from the shipped and local rules; run ast-grep once over every path; sort the findings, dropping exempt files and listing ignored ones; judge each rule's count and revision against its ceiling; write the report as text, GitHub annotations or JSON. After the judging the line splits in two: pass, at or under the ceiling, and fail, over it, with no ceiling, or with a changed revision.",
     caption="One `house-rules check`. The hooks and CI all run these same steps.") %}
{{ line("types", "M66 60H546") }}
{{ line("tests", "M546 52H674") }}
{{ line("rules", "M546 68H674") }}
{{ stop(66, 60) }}
{{ stop(186, 60) }}
{{ stop(306, 60) }}
{{ stop(426, 60) }}
{{ stop(546, 52, lines=2) }}
{{ stop(674, 52, lines=2) }}
{{ label(66, 102, "1. Config", "house-rules.toml") }}
{{ label(186, 102, "2. Rule set", ["shipped + local,", "minus those off"]) }}
{{ label(306, 102, "3. ast-grep", ["one run,", "every path"]) }}
{{ label(426, 102, "4. Sort", ["exempt files out,", "ignored lines listed"]) }}
{{ label(546, 102, "5. Judge", "count, revision") }}
{{ label(674, 102, "6. Report", ["text, GitHub", "or JSON"]) }}
{{ key(16, 183, "tests", "Pass: at or under the ceiling") }}{{ key(289, 183, "rules", "Fail: over, no ceiling, or revision changed") }}
{% endcall %}

A plain `ast-grep scan` sees none of the repository's scope settings. Its counts therefore run higher than the runner's. The JSON report shows exactly what was counted: run `house-rules check --format json` and read `findings`. The findings an ignore comment hid are under `suppressed`.

## Ceilings and revisions

A ceiling holds two numbers per rule, both written by `house-rules baseline`:

```
[ceilings]
any-in-annotation = { count = 1, revision = 1 }
tuple-record = { count = 91, revision = 1 }
```

The count makes the ratchet. When it falls, `check` still passes and prints the command that lowers the ceiling, and the lower number goes into the same pull request. A count that rises fails, whatever the rule's severity.

The revision keeps an upgrade visible. A release that makes a rule find more raises its revision, and `check` then fails until someone re-baselines. That re-baseline goes into its own pull request with the version change that caused it.

{% call table("A release changes", "Version", "Revision", "What the repository sees") %}
A new rule | minor | 1 | `check` fails: no ceiling yet
A rule finds more | minor | +1 | `check` fails: re-baseline
A rule finds less | patch | same | `check` passes and says to lower the ceiling
A new message, note or test | patch | same | nothing
{% endcall %}

## Exemptions and ignore comments

Some modules break a rule because breaking it is their job. In miri-py, `[exempt]` lists the modules where foreign JSON enters for `isinstance-shape-test`, and the two modules that declare the JSON aliases for `raw-json-dict`. A single deliberate line takes a named comment instead, `# ast-grep-ignore: <rule id>`. ast-grep drops a suppressed finding without a word, so house-rules scans the file again with the comment switched off and lists what it hid. A bare comment that names no rule fails the check wherever it is.

## Adopting it in another repository

1. Install it pinned to a release tag: `house-rules @ git+https://github.com/miri-whl/miri-py.git@house-rules-v0.3.0#subdirectory=house-rules`.
2. Write `house-rules.toml` with the repository's `paths`, and `exclude` for generated code.
3. Record today's counts with `house-rules baseline`, and commit the config file alone so the reviewer sees the starting point.
4. Gate it in CI with `house-rules check --format github`, adding `--base origin/<target>` on pull requests and a checkout that fetches full history.
5. If the repository uses Claude Code, add `house-rules hook edit` on `PostToolUse` and `house-rules hook stop` on `Stop`.

arghos and wayfinder followed these steps. Their configs record nine rules each. wayfinder holds seven of them at zero, and arghos holds six. arghos has moved to 0.3.0, and wayfinder is still on 0.2.0. The [lifecycle page](../../lifecycle/index.html) gives the steps for a later upgrade.

## What the rules cannot see

ast-grep reads syntax, one file at a time, and that sets the limits. A rule knows an enum only by its naming style, cannot tell a guard clause from a real decision, and cannot use a fact from another file. A rule that needs any of those belongs in a type checker, a test or an import contract. The [mypy page](../python/mypy/index.html) proposes a mypy plugin for the house rules that need real types.

{% call sources() %}
`house-rules/pyproject.toml`, `house-rules/src/house_rules/manifest.json`, `house-rules/src/house_rules/docs/` (`commands.md`, `configuration.md`, `ignore-comments.md`, `claude-code-hooks.md`, `upgrading.md`), `house-rules/CHANGELOG.md`
`house-rules.toml`, `.house-rules/rules/`, `tests/unit/test_house_rules_gate.py`
`docs/project/house-rules/explained.md`, sections 2, 6, 7, 8 and 9 (at commit `58d07bd`)
`house-rules --help` and `house-rules rules`, run on December 30, 2026 on a clean copy of miri-py's `main` (commit `352b6cd`)
arghos and wayfinder: `house-rules.toml` and `pyproject.toml`, read on December 30, 2026
{% endcall %}
