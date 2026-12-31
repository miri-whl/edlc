---
title: EDLC: the Enterprise Development Lifecycle
description: The home page of EDLC, our play on SDLC and ADLC: how we build enterprise software with coding agents. It explains the loop, says what a guardrail means here and links every section.
---

# EDLC: the Enterprise Development Lifecycle

How we build enterprise software with coding agents, and the guardrails and tools that hold their code to a standard.

{% call status() %}
**Status: a first draft, December 24, 2026.** The facts come from miri-py and its sister tools as they stood that day, and each count was produced by running the tool. Every page tags what it describes: {{ tag("runs") }} means it runs today, {{ tag("proposal") }} means it is written up and not built, and {{ tag("convention") }} means a written rule that no check enforces yet. The site keeps growing, and the [changelog](changelog/index.html) lists each update.
{% endcall %}

## What EDLC is

EDLC stands for Enterprise Development Lifecycle. The name is our play on two others:

{% call table("Name", "Stands for", "What it is about") %}
SDLC | Software development lifecycle | How a team plans, builds, tests and releases software
ADLC | [Agent development lifecycle](https://www.ibm.com/think/topics/agent-development-lifecycle-adlc) | Usually, how a team builds and runs AI agents
**EDLC** | Enterprise development lifecycle | How we build enterprise software when coding agents write much of the code
{% endcall %}

So the agent here is a developer on the team, and the product is ordinary enterprise software: code that many people change and others depend on. An agent can write more of it in a day than a person can read closely. The checks around the agent therefore have to do more of the work.

In practice, EDLC is the path a change takes from the first edit to a tagged release, together with the checks that run along it. An agent makes most of the edits, and a person reviews and commits them. The checks have to work for both. Our agent is Claude Code, and the same path suits any coding agent that can run hooks.

## The loop, and what goes in it { #the-loop }

Agentic coding runs as a loop. The agent edits, a check answers, and the agent edits again until the check passes. The loop is only as good as those checks: without them, an agent stops when the code looks right to it.

Many people now say that agents need guardrails in that loop. This site goes into the detail: which guardrails we run, the bug each one stops, the tool that runs it and what happens when it fails.

The tools fall into two groups. We build on standard tools wherever one already does the job: Ruff for lint and format, mypy and basedpyright for types, ast-grep for pattern rules, pytest for tests, GitHub Actions for CI and Claude Code for the agent. Where nothing existed, we wrote a small tool of our own: the MIRI Standard with miri-py, house-rules, arghos and wayfinder. The [tools page](tools/index.html) shows how they connect.

## Guardrails, made specific

The word guardrail can mean almost anything. On this site it is a check that has five properties:

1. **It names the bug it stops.** Each house rule, for example, is documented with the failure it prevents, such as a misspelled key that reads as missing instead of failing.
2. **It runs at a known point in the lifecycle.** The [lifecycle page](lifecycle/index.html) lists each point, from the edit to the release.
3. **Every caller runs the same command with the same configuration.** The agent hook, the commit hook, `make audits` and CI give one verdict on one tree.
4. **It holds a number that may only fall.** A rule the code already breaks starts at today's count, and new code may not add to it.
5. **It has evidence.** A test plants a violation and expects the check to find it, or the count is measured and recorded with the date.

A rule that lacks these is still useful, as guidance. We call it a convention, and the site lists conventions apart so that nobody mistakes one for a gate.

{% call figure(268,
     title="Six points where guardrails run",
     desc="A metro map with six stations. On your machine: an edit, with the edit hook; the end of an agent turn, with the Stop hook; a commit, with the commit hook; and a push, with make audits. On GitHub: a pull request, with CI, and a release, with the tag gate. One line, the house rules, stops at the first five. A return track leads from each of them back to the edit when a check fails.",
     caption="The house rules run at the first five points with one set of ceilings, and a failed check sends the change back to an edit. A [skill](skills/index.html) helps with a step, and a guardrail checks it. The [lifecycle page](lifecycle/index.html) gives each point in detail.") %}
<rect class="map-zone" x="500" y="0" width="236" height="268"/>
{{ note(10, 22, "Your machine", "area") }}
{{ note(10, 41, "fast, can be skipped", "muted") }}
{{ note(724, 22, "GitHub", "area end") }}
{{ note(724, 41, "strict, cannot be skipped", "muted end") }}
{{ line("release", "M574 190H682") }}
{{ line("rules", "M62 130H440l60 60H574") }}
{{ loop("M574 190V84l-10 -10H72l-10 10V102") }}
{{ loop("M168 130V84l-10 -10M278 130V84l-10 -10M388 130V84l-10 -10", arrow=false) }}
{{ note(330, 60, "a check fails: fix it and edit again") }}
{{ stop(62, 130) }}
{{ stop(168, 130) }}
{{ stop(278, 130) }}
{{ stop(388, 130) }}
{{ stop(574, 190) }}
{{ stop(682, 190) }}
{{ label(62, 164, "1. Edit", "edit hook", skills="pydantic, testing") }}
{{ label(168, 164, "2. Turn ends", "Stop hook", skills="/falsify") }}
{{ label(278, 164, "3. Commit", "commit hook", skills="/commit-cmd") }}
{{ label(388, 164, "4. Push", "make audits", skills="prose-check") }}
{{ label(574, 224, "5. Pull request", "CI", skills="/reviewpr-*") }}
{{ label(682, 224, "6. Release", "tag gate") }}
{{ key(16, 245, "rules", "House rules") }}{{ key(155, 245, "release", "Release gate") }}{{ note(300, 250, "Blue italics: a skill", "skill") }}
{% endcall %}

## The ideas behind the guardrails

- **A rule that must hold becomes a check.** A skill tells an agent what to do, and the agent may skip it. A hook runs every time, and CI runs even when a hook was skipped. Skills carry judgment only.
- **The agent writes files, and deterministic tools judge them.** wayfinder states this as its own rule: no model decides whether a run passed. The same holds for every gate on this site.
- **Write a rule before writing a tool.** A new house rule is one YAML file and one test that an existing engine runs. We wrote our own tool only for the part no standard tool covers, such as a ceiling per rule.
- **Numbers only fall.** A ceiling may be lowered in the pull request that earns it, and a rise fails the build. Some checks hold a floor instead, which may only rise.
- **One command, one configuration, every caller.** The worst failures in our audits came from callers that ran the same tool with different flags.

## The sections

{% call cards() %}
[Lifecycle](lifecycle/index.html)<br>Where each guardrail runs, from an edit to a release, and which steps can be skipped.
[Guardrails](guardrails/index.html)<br>The catalogue: each check, the bug it stops, where it runs and its evidence.
[Skills](skills/index.html)<br>The skills our agents use, how they pair with hooks, where each came from, and how [/falsify](skills/falsify/index.html) attacks a claim.
[MCP servers](mcp/index.html)<br>The servers our agents call, how often, and how [Serena](mcp/serena/index.html) edits Python by symbol.
[Testing](testing/index.html)<br>Randomness as a guardrail: random test order, random inputs with Hypothesis, and the test levels.
[Lessons](lessons/index.html)<br>What audits of our checks taught us, one theme to a page. [Commonality](lessons/commonality/index.html) shows how to find and merge copied code.
[Tools](tools/index.html)<br>One page per tool: miri, house-rules, ast-grep, Ruff, mypy, Claude Code, arghos and wayfinder. The [house-rules page](tools/house-rules/index.html) leads to the Python rules and the code patterns.
[Contribute](contribute/index.html)<br>How to report a mistake, share a lesson or change a page.
{% endcall %}

{% call sources() %}
`CLAUDE.md`, `house-rules.toml`, `.claude/settings.json`, `.pre-commit-config.yaml`, `make/test.mk`, `.github/workflows/ci.yml`
`docs/project/house-rules/explained.md` (at commit `58d07bd`)
wayfinder: `docs/architecture/method.md`
[What is the agent development lifecycle (ADLC)?](https://www.ibm.com/think/topics/agent-development-lifecycle-adlc), for the usual meaning of ADLC
The release coordination proposal behind the "what must happen is a check" idea is an internal document; its lessons are in the [lessons section](lessons/index.html).
{% endcall %}
