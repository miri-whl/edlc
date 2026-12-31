---
title: The tools, and how they fit together
description: An overview of the tools behind EDLC: the standard tools we build on and the tools we wrote. It shows how they connect and links a page for each.
---

# The tools, and how they fit together

EDLC rests on a few standard tools and four of our own. We wrote a tool of our own only where no standard tool did the job, and each of ours sits on top of a standard one where it can.

{% call status() %}
{{ tag("runs") }} Every connection on this page exists today. Each one is in a config file or a make target named under Sources.
{% endcall %}

## Tools we wrote

{% call cards() %}
[house-rules](house-rules/index.html): a small runner that holds ast-grep rules at a ceiling per rule, with hooks for Claude Code. Go straight to its [Python rules](house-rules/python/index.html) or the [code patterns](house-rules/patterns/index.html).
[Checks we wrote for one codebase](our-checks/index.html) {{ updated("2026-12-30") }}: the custom checks on a large Python service, and the bugs that led to some of them.
[miri and the MIRI Standard](miri/index.html): a standard for metadata that ships inside a Python wheel, and the tool that generates it and scores a wheel against it.
[arghos](arghos/index.html): free checks for prose that we run on our documentation, plus a paid editorial panel.
[wayfinder](wayfinder/index.html): measures how many clicks and seconds a web app takes to show a user an answer.
{% endcall %}

## Standard tools we build on

{% call cards() %}
[Python tools](python/index.html) {{ new("2026-12-30") }}: Ruff lints and formats, mypy checks types, and pyright covers what mypy leaves out.
[ast-grep](ast-grep/index.html) matches code by its structure from short YAML rules. It is the engine under house-rules.
**pytest** runs the tests, including the tests that hold the package layout.
[Claude Code](claude-code/index.html) is the coding agent. Its hooks run our checks inside the agent's loop, and its skills carry the steps that take judgment.
{% endcall %}

## How the tools connect

{% call figure(356,
     title="The tools in three layers",
     desc="Three rows. The top row is where checks run: the agent hook, the git hook, make, CI and the release. The middle row is the tools we wrote: house-rules, miri, arghos and wayfinder. The bottom row is the standard tools we build on: ast-grep, Ruff, mypy, basedpyright and pytest. An arrow shows house-rules running on ast-grep.",
     caption="The three layers. Every tool in the lower two rows runs at one or more of the points in the top row.") %}
{{ note(16, 20, "Where checks run", "area") }}
{{ line("types", "M86 56H650") }}
{{ stop(86, 56) }}
{{ stop(227, 56) }}
{{ stop(368, 56) }}
{{ stop(509, 56) }}
{{ stop(650, 56) }}
{{ label(86, 90, "agent hook") }}
{{ label(227, 90, "git hook") }}
{{ label(368, 90, "make") }}
{{ label(509, 90, "CI") }}
{{ label(650, 90, "release") }}
{{ note(16, 136, "Tools we wrote", "area") }}
<rect class="map-chip rules" x="16" y="150" width="167" height="60" rx="10"/>
{{ label(100, 177.0, "house-rules", "code patterns") }}
<rect class="map-chip types" x="195" y="150" width="167" height="60" rx="10"/>
{{ label(278, 177.0, "miri", "+ the standard") }}
<rect class="map-chip tests" x="374" y="150" width="167" height="60" rx="10"/>
{{ label(458, 177.0, "arghos", "prose") }}
<rect class="map-chip release" x="553" y="150" width="167" height="60" rx="10"/>
{{ label(636, 177.0, "wayfinder", "findability") }}
{{ loop("M81 212V280") }}
{{ note(104, 254, "adds ceilings to", "") }}
{{ note(262, 284, "Standard tools we build on", "area") }}
<rect class="map-chip " x="16" y="296" width="131.2" height="44" rx="10"/>
{{ label(82, 323.0, "ast-grep") }}
<rect class="map-chip " x="159.2" y="296" width="131.2" height="44" rx="10"/>
{{ label(225, 323.0, "Ruff") }}
<rect class="map-chip " x="302.4" y="296" width="131.2" height="44" rx="10"/>
{{ label(368, 323.0, "mypy") }}
<rect class="map-chip " x="445.6" y="296" width="131.2" height="44" rx="10"/>
{{ label(511, 323.0, "basedpyright") }}
<rect class="map-chip " x="588.8" y="296" width="131.2" height="44" rx="10"/>
{{ label(654, 323.0, "pytest") }}
{% endcall %}

The tools share more than a folder of scripts. Each link below exists in a config file or a make target.

{% call table("Tool", "Runs house-rules", "Scored by miri", "Checked by arghos", "Shares the layout standard") %}
miri-py | yes, 10 rules, in CI | yes, in CI, with pinned scores | its docs, through a skill | yes
house-rules | it is the runner | yes, in its own CI job | not measured | no; it is one small package
arghos | yes, 9 rules recorded | yes, as a report (`make miri`) | not measured | yes, the standard is written there
wayfinder | yes, 9 rules recorded | yes, as a report (`make miri`) | not measured | yes
{% endcall %}

Three of the tools also ship a Claude Code plugin. miri's plugin adds two MCP servers and two skills, and arghos and wayfinder each ship skills and an MCP server configuration. An agent working in any of the repositories can therefore score a wheel, check a page of prose or read a package's metadata without leaving its session.

## Why we build on standard tools

A standard tool brings a tested parser, years of edge cases and documentation that we do not have to write. The MIRI Standard states the same idea as one of its six principles, "reuse the existing stack": identity is a purl, advisories are OSV records and SBOMs follow existing formats. When we needed something no tool had, we wrote the smallest piece that fills the gap. house-rules is the clearest example: ast-grep matches the patterns, and the runner adds only what ast-grep lacks, a ceiling per rule, a revision, a scope and the hooks.

{% call sources() %}
`pyproject.toml`, `house-rules.toml`, `house-rules/pyproject.toml`, `.github/workflows/ci.yml`, `.github/workflows/house-rules.yml`, `plugins/miri/README.md`
arghos: `house-rules.toml`, `Makefile` (target `miri`), `docs/design/layout-standard.md`, `plugin/`
wayfinder: `house-rules.toml`, `make/Makefile.quality` (target `miri`), `docs/development/miri-score.md`, `plugin/`
MIRI Standard: `README.md` (Core Principles)
{% endcall %}
