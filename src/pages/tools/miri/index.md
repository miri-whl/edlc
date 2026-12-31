---
title: miri, miri-py and the MIRI Standard
description: What the MIRI Standard is, what miri-py does with it, and how scoring a wheel against the standard works as a guardrail. Covers miri score, the dogfood gate and the release gate.
---

# miri, miri-py and the MIRI Standard

The MIRI Standard defines the metadata a Python wheel should carry. With it, an agent or a security scanner can read the package's identity and state from the installed artifact. miri-py is its reference implementation, and its `miri` command scores a wheel against the standard.

{% call status() %}
{{ tag("runs") }} Measured on December 24, 2026 with miri 0.12.0. The check definitions come from MIRI Standard 0.12.0. It defines 45 checks for Python wheels, and 43 of them are active. That count comes from miri-py's registry at run time, and it moves with each release of the standard.
{% endcall %}

## What the standard asks for

The standard defines metadata that ships inside the wheel, offline and tied to the exact version of the code. Its core layer, Miri Core, declares the package's identity as a purl. Core also says where to find the package's security advisories and whether the package is still supported. The Full profile adds a structured index of the package's API, usage examples, and rules that keep deprecations consistent so that nothing is removed in silence.

The standard is public at [miri-whl/miri-standard](https://github.com/miri-whl/miri-standard). One of the standard's six principles is to reuse the existing stack: identity is a purl, advisories are OSV records, and SBOMs follow the existing formats. It defines no format of its own where one already exists.

The standard groups its checks into families. Its MIRI-PY family judges a Python wheel. MIRI-CLI judges any command-line program, and MIRI-SURFACE judges a discovery server that answers an agent's questions about installed packages. A fourth family, MIRI-MCP, is proposed. A project runs the families that match what it ships.

## What miri does

One command, `miri`, fronts both halves of the work. Its generator side (`miri init`, `miri generate`, `miri build`) reads the source and writes the agent metadata into the wheel. The linter side (`miri score`) reads a built wheel and judges it against every active check, without running the package's code unless asked. An agent reaches the same work through MCP: `miri serve` scores the project's wheel and plans each fix for a person to approve, and `miri mcp` serves the metadata of installed packages.

{% call figure(262,
     title="From source to a score, and the gates that read it",
     desc="The project's source goes into miri build, which writes a wheel carrying agent metadata. miri score reads the wheel and the standard's check definitions and writes a report with a conformance score, a health score and the MUST failures. Three gates read the report: miri-py's CI asserts pinned scores, the release build stops on a MUST failure, and sister tools keep the score as a report.",
     caption="The scoring path. The same report feeds three kinds of gate.") %}
{{ line("types", "M70 90H480") }}
{{ line("release", "M210 196H380l90 -90H480") }}
{{ line("tests", "M480 98H620") }}
{{ stop(70, 90) }}
{{ stop(210, 90) }}
{{ stop(340, 90) }}
{{ stop(210, 196) }}
{{ stop(480, 90, lines=2) }}
{{ stop(620, 98) }}
{{ label(70, 124, "Source", "the project") }}
{{ label(210, 124, "miri build") }}
{{ label(340, 124, "Wheel", "+ agent metadata") }}
{{ label(210, 230, "Check definitions", "from the standard") }}
{{ label(480, 68, "miri score") }}
{{ label(620, 40, "Report", ["conformance, health,", "MUST failures"]) }}
{{ label(620, 136, "Three readers:") }}
{{ note(620, 156, "CI asserts pinned scores", "muted mid") }}
{{ note(620, 174, "release stops on a MUST failure", "muted mid") }}
{{ note(620, 192, "sister tools keep the score", "muted mid") }}
{% endcall %}

Each standard check is bound by a rule file under `policy/rules/`. A rule names either a declarative operator or a native implementation in Python, and the declarative audit keeps that balance from sliding back toward code. One module, `context.py`, is the single reader of the wheel, so every check sees the same answer to questions such as "is this file inside the import package?"

The check definitions are never typed into miri-py. They ship in the standard's own checks package, and `make sync-checks` pins the release wheel by URL and SHA-256. Each check's identity, level, weight and severity come from there. miri-py's registry also records the commit of the standard that the definitions were read from.

## miri as a guardrail

miri scores other projects, and it also gates its own repository and its sister tools.

{% call entry() %}
In miri-py's CI | A dogfood step builds miri-py's wheel and scores it twice. The step asserts a conformance of 98 with 53 points assessed. When examples run, it asserts 98 with 63 points assessed. Both runs must show a health score of 99.8 and no MUST failure. Both runs also report the grade "undetermined", and the step expects that grade. In the default run, three MUST checks need the package's code to run and go unassessed. In the second run, one MUST check still needs a previous release, which this step does not give it. A separate step, `make compare-release`, compares the wheel with the last release.
For house-rules | The house-rules workflow builds the house-rules wheel with miri, scores it with its examples run and fails on any MUST failure or a score below 98.
At release | The release workflow builds with `miri build --attest --verify`. A MUST failure ends that build. The attestation binds the conformance claim to the wheel's contents, and anyone who installs the wheel can check the claim against it.
For sister tools | arghos and wayfinder each have a `make miri` target that builds the wheel and scores it as a report, without failing the build. On December 21, 2026, wayfinder recorded a score of 19 and eleven failing MUST checks. Those checks suit a library that agents import, and wayfinder is a tool that people and agents drive.
{% endcall %}

## What is not built yet

{{ tag("proposal") }} The MIRI-MCP family is proposed. According to wayfinder's own notes, miri cannot yet check another tool's command line, and wayfinder's plan to gate on MIRI-CLI waits for that. wayfinder's score still runs only on a developer's machine. That choice dates from when miri-py was private and wayfinder's CI could not install it. miri-py is public now, so CI could run the score.

{% call sources() %}
`CLAUDE.md` (what the project is, the linter side), `docs/project/miri-families.md`, `plugins/miri/README.md`
`make/lint.mk` (target `sync-checks`), `src/miri_py/features/score/engine/`
`.github/workflows/ci.yml` (dogfood step, read on December 30, 2026), `.github/workflows/house-rules.yml` (job `score`), `.github/workflows/release.yml`
`miri --help` and `get_registry().active()`, run on December 24, 2026
MIRI Standard: `README.md`; wayfinder: `docs/development/miri-score.md`; arghos: `Makefile`
{% endcall %}
