---
title: The lifecycle: where each guardrail runs
description: Walks a change from a coding agent's edit to a tagged release, and names the guardrail at each step. It says which steps can be skipped and which cannot.
---

# The lifecycle: where each guardrail runs

A change in miri-py passes six points between the first edit and a tagged release. The same checks run at several of them, and each point trades speed for strictness.

{% call status() %}
{{ tag("runs") }} Everything on this page runs today in miri-py, except where a line is tagged otherwise. Its commands are copied from the files listed under Sources.
{% endcall %}

## The six points

{% call figure(376,
     title="The lifecycle of a change, drawn as a metro map with its loops",
     desc="Six stations from left to right. On your machine: an edit, the end of a turn, a commit and a push. On GitHub: a pull request and a release. The house rules line stops at the first five. The types line joins at the end of a turn and the tests line at the commit, and both end at the pull request. Under five of the stations is a skill or command for that step: pydantic and testing, falsify, commit-cmd, prose-check and the reviewpr commands. The release line runs from the pull request to the release. Two kinds of loop lead back to the edit. In the short ones the agent fixes what the edit hook or the Stop hook found. In the long one a failure at the commit, the push or the pull request sends the change back to be edited again.",
     caption="Each coloured line is a kind of check, and each station is a point where it runs. The arrows are the loops: a failed check sends the change back to an edit. The purple loops belong to the agent. The blue italics name a skill or command that helps with the step. Ruff is not drawn; it runs at the commit and in CI.") %}
<rect class="map-zone" x="508" y="0" width="228" height="376"/>
{{ note(10, 22, "Your machine", "area") }}
{{ note(10, 41, "can be skipped", "muted") }}
{{ note(724, 22, "GitHub", "area end") }}
{{ note(724, 41, "cannot be skipped", "muted end") }}
{{ line("release", "M586 278H688") }}
{{ line("rules", "M102 172H464l90 90H586") }}
{{ line("types", "M222 188H457.4l90 90H586") }}
{{ line("tests", "M326 204H450.8l90 90H586") }}
{{ loop("M586 262V88l-10 -10H98l-10 10V144") }}
{{ loop("M326 172V88l-10 -10M428 172V88l-10 -10", arrow=false) }}
{{ loop("M222 172V128l-10 -10H126l-10 10V144", agent=true) }}
{{ loop("M90 172V196l-10 10H38l-10 -10V182l10 -10H61", agent=true) }}
{{ note(350, 64, "a check fails: fix it and edit again") }}
{{ note(169, 148, "agent fixes it") }}
{{ stop(102, 172, width=48) }}
{{ stop(222, 172, lines=2) }}
{{ stop(326, 172, lines=3) }}
{{ stop(428, 172, lines=3) }}
{{ stop(586, 262, lines=3) }}
{{ stop(688, 278) }}
{{ label(102, 236, "1. Edit", "hook edit", skills="pydantic, testing") }}
{{ label(222, 236, "2. Turn ends", "hook stop", skills="/falsify") }}
{{ label(326, 236, "3. Commit", "pre-commit", skills="/commit-cmd") }}
{{ label(428, 236, "4. Push", "make audits", skills="prose-check") }}
{{ label(586, 326, "5. Pull request", "CI", skills="/reviewpr-*") }}
{{ label(688, 326, "6. Release", "tag gate") }}
{{ key(16, 355, "rules", "House rules") }}{{ key(155, 355, "types", "Types") }}{{ key(250, 355, "tests", "Tests") }}{{ key(345, 355, "release", "Release") }}{{ note(16, 334, "Blue italics: a skill or command for this step", "skill") }}
{% endcall %}

## Agent hooks: Claude Code today, any agent in principle

The first two points run as agent hooks. An agent hook is a command that a coding agent runs by itself at a fixed moment, such as after an edit. The idea does not depend on one product. A coding agent can take part if it does three things:

- it runs a command after each edit and says which file changed;
- it runs a command when the agent ends its turn;
- it shows the command's message to the model when the command fails.

{{ tag("runs") }} Our hooks are wired for Claude Code, and the steps below describe that setup. {{ tag("proposal") }} The hook commands read Claude Code's event format, so another agent needs a small adapter, and none is built. Until then, work done with another agent is checked at the commit and in CI, by the same rules.

## Skills in the loop

A hook tells the agent that a result is wrong. A [skill](../skills/index.html) helps it get the result right, and it covers the steps no script can judge. The agent loads `pydantic` or `testing` while it writes, and `prose-check` before a page is published. When it reports that something is fixed, [`/falsify`](../skills/falsify/index.html) sends a fresh agent to prove it wrong. {{ tag("convention") }} None of these runs by itself, so each check that must hold is also a hook or a CI gate.

## MCP servers in the loop

An [MCP server](../mcp/index.html) gives the agent tools for a step, such as a browser to check a page or the metadata of an installed package. A server that edits files needs care, because an edit hook watches only the tools its settings name. The Stop hook, the commit hook and CI look at the files themselves, so they still catch the change. The [Serena page](../mcp/serena/index.html) shows how miri-py closed that gap.

## 1. An edit lands

Claude Code runs `house-rules hook edit` after every `Edit`, `Write` or `MultiEdit` call. In miri-py it also runs after an edit through Serena. The hook scans the edited file twice: once as it is now and once as `HEAD` has it. It complains only when a rule's count in that file went up, or when the edit added a bare `# ast-grep-ignore` that names no rule. A file with twelve old findings that gains a thirteenth is reported, and a file whose old findings stay put is left alone.

A complaint is exit code 2, and Claude Code hands the message to the model while the edit is still fresh. The edit has already been made when the hook runs. This step gives feedback, and the later steps do the enforcing.

## 2. The agent's turn ends { #the-agents-turn-ends }

When Claude Code ends a turn, `house-rules hook stop` runs if any file under the configured paths differs from `HEAD`. It runs `house-rules check` and then each command in the `stop-also` list of `house-rules.toml`. In miri-py the `stop-also` commands are the two type gates that need real types and so stay in Python:

```
poetry run basedpyright
poetry run python scripts/isinstance_audit.py --ceiling 99
```

A failure exits 2, and the turn goes on so the agent can fix it. A second failure in a row lets the turn end. A failure the agent cannot fix therefore never holds the session forever. That isinstance ceiling must match the one CI holds, and a test in `tests/unit/test_house_rules_gate.py` fails when the two differ.

## 3. A commit

The commit hook comes from `.pre-commit-config.yaml`. It runs the same commands CI runs: Ruff's format check and lint over both source trees, mypy through `make mypy-check`, every audit through `make audits`, and the unit tests not marked slow.

A commit hook can be skipped. A person can skip it with `--no-verify`, or by committing from a clone that never ran `pre-commit install`. The file's own header records that until December 23, 2026 the hook had drifted from CI and was not installed in the clone where most commits were made. That is why CI repeats every check the hook makes.

## 4. Before a push

Two make targets repeat CI's gates on the developer's machine. `make audits` runs every audit at CI's own ceiling, starting with `house-rules check`. `make test-ci` runs CI's exact test job. It includes the slow tests and runs them in parallel and in random order against the coverage floor. When `make audits` and CI disagree, the comment above the target says which one to trust: the workflow is right, and the make target is the bug. The [testing page](../testing/index.html) compares each test run with CI's.

## 5. A pull request

The CI workflow runs one job with sixteen gates after the install steps. Each gate is one command, and most hold a number that may only move one way.

{% call table("Gate", "Command or number") %}
Lint and format | `ruff format --check` and `ruff check` over `src/` and `miri-framework/src/`
Tests | pytest in parallel, coverage at least 65 per cent
Public names | `make compare-release`: none removed since the last release unless accepted
Dogfood | build miri-py's wheel and score it; the scores are pinned
Types | mypy at a ceiling of 0 errors
House rules | `house-rules check --format github`, with `--base` on a pull request
Index-position literals | ceiling 29
Tests the types already answer | basedpyright at 0
isinstance on untyped values | ceiling 99
File size | every source file under the length the team agreed on; ours is 700 lines
Constants nobody imports | 0
Check ids | every literal resolves; 0 in source, ceiling 267 in tests
Docs | `mkdocs build --strict`
Declarative rules | a floor of 49, which may only rise
Import direction | the framework never imports the product
Conformance map | every family at its pinned coverage
{% endcall %}

With `--base origin/main`, the house-rules step marks only the findings the target branch lacks. A rule one over its ceiling therefore marks the new line, and leaves alone the dozens of old ones. That marking changes nothing in the verdict. To read the target branch, the runner needs the full history, so the CI checkout fetches it. A second workflow, `house-rules.yml`, runs when the `house-rules/` folder changes: it lints, type-checks and tests the runner, installs its wheel in a clean environment and scores it with miri.

One part is unverified here. A GitHub setting can require that CI job before a merge, and this draft did not read that setting.

## 6. A release

Pushing a tag starts `release.yml`. Its first step asks GitHub whether the CI job passed on the exact commit the tag names, polling for up to 30 attempts, and refuses to release when no passing run exists. The comment above that step gives the reason for it: version 0.9.0 was tagged while `main` was still behind the tag. CI had never seen the tagged commit, and a consumer installed the artifact before anyone noticed.

After that gate the workflow checks that the tag matches the packaged version, builds the wheel with `miri build --verify` so a MUST failure stops the build, scores it, writes an SBOM, bundles the advisories, writes `SHA256SUMS` and attaches everything to the release. Its third-party actions are pinned to commit SHAs, and a pinned action cannot change when someone moves its tag.

## When the rules themselves change

An upgrade of house-rules can add a rule or make one find more. A new rule arrives in a minor version at revision 1. After the upgrade, `house-rules check` fails on any rule without a ceiling and on any rule whose revision changed, and it names the command that fixes each one. The upgrade goes in its own pull request:

1. Change the version tag in the dependency line, install, and run `house-rules check`.
2. For each rule it names, record today's count with `house-rules baseline <rule>`, fix the findings, or turn the rule off under `off`.
3. Commit `house-rules.toml` with the version change. The reviewer then sees each new count beside the version that caused it.

miri-py installs the runner from its own source tree, so it has no tag to change. arghos and wayfinder pin the tag.

## Which steps can be skipped

{% call table("Kind of check", "Use it when", "Can it be skipped?") %}
Agent hook | The agent should see a problem while it still has the context to fix it | Yes: only an agent with the hook wired runs it, today Claude Code, and it gives way on its own errors
git hook | A rule must hold on every commit, and its check takes seconds | Yes: `--no-verify`, or a clone that never installed it
make target | A person wants CI's verdict before pushing | Yes; running it is up to the person
CI | It must hold before a merge, or it is too slow for a commit | No
Skill | The step takes judgment: drafting, reviewing, proposing | Yes, so a skill is never the only guard
{% endcall %}

The table generalises the lesson of our audits: every check that matters runs in CI, and the earlier copies exist to give faster feedback. The page on [checks that run](../lessons/checks-that-run/index.html) tells how that lesson was learned.

{% call sources() %}
`.claude/settings.json`, `house-rules.toml`, `house-rules/src/house_rules/docs/claude-code-hooks.md`, `house-rules/src/house_rules/docs/upgrading.md`, `.claude/skills/`, `.claude/commands/`
`.pre-commit-config.yaml`, `make/test.mk` (targets `audits` and `test-ci`)
`.github/workflows/ci.yml`, `.github/workflows/house-rules.yml`, `.github/workflows/release.yml`
`tests/unit/test_house_rules_gate.py`
`docs/project/house-rules/explained.md`, section 5 (at commit `58d07bd`)
{% endcall %}
