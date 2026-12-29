---
title: Keep one copy of each check
description: Lessons on running one tool one way: callers that pass different flags, scripts that were copied and drifted, and settings that make two repositories impossible to compare.
---

# Keep one copy of each check

The same check, kept in several places, ends up giving several answers. These lessons are about having one copy of it, called one way.

## One tool, scored several ways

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

## Copies drift

Shared scripts had been copied between repositories and then edited in place. One regression script existed in four copies, and all four differed. A baseline-config reader had three identical copies and one fork, in a repository whose own config said the copies were kept identical on purpose. A shared library already had a reader for the same file, and none of the copies used it.

**The lesson:** ship a shared check as a versioned package, and pin each repository to a release. house-rules is built that way: one wheel holds the runner and its rules, and a repository installs it from a tag. Before house-rules, miri-py kept one script per audit. Each script had its own parser and its own copy in the agent hook. Moving to the runner deleted five of those scripts, and a test fails if any of them comes back.

## The same tool, configured differently, gives numbers nobody can compare

The audited repositories ran the same linter with a line length of 120 in one and 90 in the others. They failed a dependency audit at different severities, and pinned different versions of shared tools. Because of those differences, a count from one repository meant nothing in another. Shared rules, shared versions and shared settings come first; only then can a team compare repositories.

{% call sources() %}
An internal audit of checks across four repositories, dated December 22, 2026
miri-py: `make/test.mk`, `house-rules.toml`, `tests/unit/test_house_rules_gate.py`
{% endcall %}
