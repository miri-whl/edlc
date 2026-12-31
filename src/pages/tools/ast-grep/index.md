---
title: ast-grep: how we add a rule
description: What ast-grep is and why we write house rules with it. Walks through adding a rule step by step: the pattern, the test file, the count and the ceiling.
---

# ast-grep: how we add a rule

ast-grep finds code by its structure. A rule is a short YAML file holding a pattern that looks like the code it bans, and every rule has a test file beside it. We write our house rules this way, and house-rules runs them.

{% call status() %}
{{ tag("runs") }} ast-grep 0.51.4, pinned by house-rules 0.3.0. The steps below are the ones miri-py follows for its own rule in `.house-rules/`.
{% endcall %}

## Why ast-grep

ast-grep parses each file into a syntax tree and matches patterns against that tree. A pattern therefore skips comments and strings and ignores line breaks, two things a grep for text cannot do. A name that starts with `$` matches any code in that position, `$$$` matches any run of arguments, and `constraints` narrow what each name may be.

Before ast-grep, each new rule in our repositories meant a new Python checker with its own parser, its own commit hook, its own CI step and its own baseline. With ast-grep a rule is one YAML file and one test file, and the runner, the hooks and CI pick it up with no change. A reviewer reads a rule's pattern and sees the code it bans.

Our use of it came out of an internal proposal. In the proposal's trial on another codebase, ast-grep versions of five existing Python checkers found the same violations line for line, apart from 2 cases out of several thousand in one of them. The trial also found two faulty drafts by running each one beside the checker it replaced: one raised 3 false alarms and one missed 509 cases.

## Where a new rule belongs

ast-grep is the right home for some rules and the wrong one for others. To find a rule's home, we ask four questions in order:

{% call figure(262,
     title="Choosing where a new rule belongs",
     desc="A line with four stations, read from left to right. Does Ruff, mypy or basedpyright already do it? If yes, configure that tool. If no: does it need real types, or facts from several files? If yes, use a type checker, a test or an import contract. If no: can it be written as code that looks like this? If yes, write an ast-grep rule and hold it with house-rules. If no, leave it to code review, and mark it as a convention.",
     caption="Four questions, asked in order. Most rules stop at the first or the third.") %}
{{ line("types", "M90 84H680") }}
{{ line("tests", "M90 84l60 60V182") }}
{{ line("tests", "M290 84l60 60V182") }}
{{ line("tests", "M490 84l60 60V182") }}
{{ stop(90, 84) }}
{{ stop(290, 84) }}
{{ stop(490, 84) }}
{{ stop(680, 84) }}
{{ stop(150, 182) }}
{{ stop(350, 182) }}
{{ stop(550, 182) }}
{{ note(220, 72, "no", "muted mid") }}
{{ note(420, 72, "no", "muted mid") }}
{{ note(620, 72, "no", "muted mid") }}
{{ note(138, 122, "yes", "muted") }}
{{ note(338, 122, "yes", "muted") }}
{{ note(538, 122, "yes", "muted") }}
{{ label(90, 34, "Do Ruff, mypy or") }}
{{ label(90, 54, "basedpyright do it?") }}
{{ label(290, 34, "Does it need types,") }}
{{ label(290, 54, "or several files?") }}
{{ label(490, 34, "Can it be written as") }}
{{ label(490, 54, "code like this?") }}
{{ label(150, 216, "Configure it") }}
{{ label(350, 216, "Type checker, test", "or import contract") }}
{{ label(550, 216, "ast-grep rule", "held by house-rules") }}
{{ label(680, 118, "Code review", "as a convention") }}
{% endcall %}

ast-grep knows no types and sees one file at a time. A rule that needs either belongs further up the ladder. In miri-py two such gates stay in Python: basedpyright's three "unnecessary test" rules, and the isinstance audit that asks basedpyright for each value's declared type.

## Adding a rule, step by step

A rule that only one repository needs lives in that repository. These steps follow miri-py's own rule, `outcome-status-compare`.

1. **Write the rule.** One rule per file, named for its id, in the folder `house-rules.toml` lists under `local-rules`. In miri-py that is `.house-rules/rules/`.
2. **Write its test.** A file in `.house-rules/rule-tests/` lists code the rule must accept under `valid` and code it must flag under `invalid`. The tests sit beside the rules folder and outside it, because ast-grep reads every YAML file under a rule folder as a rule.
3. **Run the test.** `ast-grep test --config .house-rules/sgconfig.yml`, with `-U` once to write the snapshots.
4. **See the count.** `house-rules rules` shows what the rule finds today. While shaping the pattern, `house-rules config` writes a merged config for one-off `ast-grep run` searches.
5. **Compare.** When the rule replaces an older checker, run both and compare their findings line by line.
6. **Record the ceiling.** `house-rules baseline <id>` writes today's count and the rule's revision into `house-rules.toml`. The rule and its ceiling go into one pull request.

No hook and no CI step changes. The edit hook, the Stop hook, `make audits` and CI all run `house-rules check`, and that command reads every rule folder.

## One rule, as an illustration

This is the matching part of `outcome-status-compare`. It flags code that compares an outcome's status with an enum member, when the outcome can answer the question itself:

```
id: outcome-status-compare
language: python
severity: error
message: Ask the outcome (passed, failed, skipped) instead of comparing its status with OutcomeStatus.
metadata:
  revision: 1
rule:
  any:
    - pattern: $STATUS is OutcomeStatus.$MEMBER
    - pattern: $STATUS == OutcomeStatus.$MEMBER
    # ... and the other six orders and operators
```

Two lines from its test file show the rule's contract. The first line must pass, and the second must be flagged:

```
valid:
  - "ok = outcome.passed"
invalid:
  - "ok = outcome.status == OutcomeStatus.FAILED"
```

The [rule catalogue](../house-rules/python/index.html) links to a page for each shipped rule, generated from the rule files.

## Changing a rule later

Raise `metadata.revision` when a change makes the rule find more: a wider pattern, or a fixed miss. With a new revision, `check` fails until someone runs `house-rules baseline <id>`, and the new count arrives in a reviewed pull request. A change that makes the rule find less keeps its revision. The rule's count then falls, and `check` says to lower the ceiling.

## Other things ast-grep can do

The same rule files could run in more places than we use today. ast-grep has a language server and an editor extension, and with them a rule can underline a violation while someone types. A rule with a `fix:` can also rewrite old code during a large refactor. ast-grep also reads languages other than Python, so the same approach could cover other code. {{ tag("proposal") }} None of these uses is wired up in our repositories yet.

{% call sources() %}
`house-rules/src/house_rules/docs/local-rules.md`, `house-rules/src/house_rules/docs/rules.md`
`.house-rules/sgconfig.yml`, `.house-rules/rules/outcome-status-compare.yml`, `.house-rules/rule-tests/outcome-status-compare-test.yml`
`house-rules/pyproject.toml` (the pin), `house-rules.toml`
`ast-grep test` on both rule folders, run on December 26, 2026: 1 and 9 rules passed
An internal proposal for ast-grep house rules, December 23, 2026, and its trial; [the ast-grep rule guide](https://ast-grep.github.io/guide/rule-config.html)
{% endcall %}
