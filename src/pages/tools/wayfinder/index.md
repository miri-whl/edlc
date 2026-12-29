---
title: wayfinder: measuring how findable an answer is
description: What wayfinder measures in a web app and why it keeps models out of scoring. Also how it shares the layout, the house rules and the miri score with the other tools.
---

# wayfinder: measuring how findable an answer is

wayfinder measures how hard a web app makes it to find an answer. A goal is written as a spec, and wayfinder reports how many clicks and seconds the app takes to show the true answer. Its own rule is the same one our guardrails follow: an agent may write files, and deterministic tools judge them.

{% call status() %}
{{ tag("runs") }} wayfinder is a private repository. This page describes it and does not link to it. It is early: its README says it has every command of its method and has studied one app so far.
{% endcall %}

## What it measures

A front end changes every week, and the question "is this easier now?" is usually answered by opinion. wayfinder turns that question into numbers a team can compare from one version to the next. The numbers answer three smaller questions. Can a user find the answer at all, and all of it? How many clicks and seconds does the answer take from the landing page? And what got in the way: a dead link, a cut-off value, or two pages that disagree?

The same goal is measured on today's app and on a design's prototype, before anything is built. After the rebuild it is measured again, and the next run shows whether the goal got easier.

## Three layers, and one step with a model

{% call figure(232,
     title="Spec, explore and replay",
     desc="Three stations. The spec is a short YAML file per goal: the question, the true answer as a rule, and a budget of clicks and seconds. Explore is the only step with a model: an agent walks toward the goal once with read-only tools, and the best path is saved as a script when two replays agree. Replay walks the script with no model, every run, and measures clicks, seconds and how much of the true answer the last page shows. A shaded zone around the replay marks that no model judges anything there.",
     caption="wayfinder's three layers. The one step that uses a model never produces a number.") %}
<rect class="map-zone" x="440" y="0" width="296" height="232"/>
{{ note(724, 22, "No model judges anything", "area end") }}
{{ line("release", "M110 120H310") }}
{{ line("tests", "M310 120H590") }}
{{ loop("M607 120V76l-10 -10H583l-10 10V92") }}
{{ note(590, 50, "every run") }}
{{ stop(110, 120) }}
{{ stop(310, 120) }}
{{ stop(590, 120, width=48) }}
{{ label(110, 154, "1. The spec", ["the goal, the true answer", "as a rule, a budget"]) }}
{{ label(310, 154, "2. Explore", ["the only step with a model:", "an agent finds a path once"]) }}
{{ label(590, 154, "3. Replay and measure", ["clicks, seconds, and how much of", "the true answer the last page shows"]) }}
{{ note(310, 222, "kept when two replays agree", "muted mid") }}
{% endcall %}

The **spec** says what the user wants to know and never where to click. Its true answer is an oracle, a rule such as "the lowest value in this list". wayfinder reads that answer through the browser on each record's own page. Before any of that, `wayfinder check` refuses a missing field, an unknown key or a quantity word with no number.

In **explore**, an agent walks toward the goal with three read-only tools: look, click and back. A tool, and never the agent, reads each page it reached for the true answer. The agent's best path is saved as a script of clicks, by each control's role and visible name, and the script is kept only when two replays agree.

The **replay** walks that script with no model. Every run can therefore be compared with the last. Each run records every click with a screenshot and the accessibility tree, how much of the true answer the last page shows, and the clicks and seconds against the budget.

## What it shares with the rest of EDLC

wayfinder is a separate product, and it follows the same engineering rules as miri-py.

- **Deterministic judging.** Its project rule says no model is used at replay time, in scoring, or in deciding whether the answer was right. When one of those needs judgment, the spec is missing something, and the spec gets fixed.
- **The shared layout.** wayfinder, arghos and miri are adopting one shape: one Python package, a command line for people and an MCP server for agents, over one core. wayfinder holds its layers with import-linter contracts in `make lint` and the commit hook.
- **The house rules.** Its `house-rules.toml` records nine rules, as of December 26, 2026. Seven are held at zero. `any-in-annotation` has a ceiling of 3, and `record-spill` has a ceiling of 8.
- **A miri score, as a report.** `make miri` builds the wheel and scores it with a miri-py checkout. It recorded 19 on December 21, 2026. The failing MUST checks suit a library that agents import, and wayfinder is a tool people and agents drive.
- **The same code rules.** Pydantic models at boundaries, typed containers, enums with behaviour on them, a limit on file length that a script enforces, and no suppression comment without discussing it first.
- **Skills for judgment, commands for the rest.** Each wayfinder skill ends by running a command. A skill never writes a run record and never decides pass or fail.

## Could wayfinder check our documentation? {{ tag("proposal") }}

wayfinder works on any web app through the browser, and a documentation site is a web app. A wayfinder spec could ask how many clicks it takes, from the home page, to find the command that adopts house-rules. Such specs would measure whether this site, or the docs site, makes answers easy to find. Nobody has tried this use yet, and it is listed as a question for the owner.

{% call sources() %}
wayfinder: `README.md`, `CLAUDE.md`, `docs/architecture/method.md`, `docs/architecture/shared-layout.md` (section 1)
wayfinder: `house-rules.toml`, `docs/development/miri-score.md`, `make/Makefile.quality`
{% endcall %}
