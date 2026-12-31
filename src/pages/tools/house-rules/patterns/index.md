---
title: Patterns we enforce in enterprise code
description: The code patterns we hold enterprise Python to, such as typed models at boundaries, no magic values and one service path for the CLI and the MCP server. Each says whether a check enforces it or it is a convention.
---

# Patterns we enforce in enterprise code

These are the code patterns we hold enterprise Python to. Each entry says what the pattern is, why we want it, and what enforces it today.

{% call status() %}
Each pattern carries a tag. {{ tag("runs") }} means a check fails the build when the pattern is broken. {{ tag("convention") }} means the pattern is written in `CLAUDE.md` or a skill, and a reviewer has to catch a break. Several patterns are part checked and part convention, and the entry says which part is which.
{% endcall %}

## 1. Typed records at every boundary {{ tag("runs") }}

Structured data is a frozen Pydantic model or a frozen dataclass, and never a bare `dict`. A consumer that reads only part of a larger document models the slice it reads. It validates that slice once with `model_validate` where the data enters. Outside a model, a plain mapping is allowed only at a true boundary: a wheel's metadata JSON, an index API or a subprocess's output. At those boundaries the code uses one of two named aliases, `JsonObject` or `JsonDocument`, declared once in `miri_framework/json_types.py`.

A record whose field names are strings fails in quiet ways. A misspelled key reads as missing, and a renamed field breaks every reader without a type error. A model names each field once and lets the type checker follow it everywhere.

**Enforced by:** five house rules ([`raw-json-dict`](../python/raw-json-dict/index.html), [`bare-container-annotation`](../python/bare-container-annotation/index.html), [`any-in-annotation`](../python/any-in-annotation/index.html) at 1, [`isinstance-shape-test`](../python/isinstance-shape-test/index.html) and [`record-spill`](../python/record-spill/index.html), the rest at 0), the isinstance audit and basedpyright. A sixth rule, [`tuple-record`](../python/tuple-record/index.html), finds [tuples whose values have no names](../../../lessons/named-values/index.html). It runs in miri-py at a ceiling of 91 and comes in the next house-rules release. That models are frozen is a convention.

## 2. Named constants instead of bare literals {{ tag("runs") }} {{ tag("convention") }}

String and number literals live as typed constants in a constants package, named in capitals with a prefix that says what kind of value each one is, such as `FIELD_`, `ERROR_` or `DEFAULT_`, and annotated `Final`. A fixed set of values is a `StrEnum`, and code uses the enum member itself instead of a string copy of it.

**Enforced by:** three checks. The index-literal audit counts literals used as lookup keys. The dead-constant audit fails on a constant nobody imports. The house rule [`enum-no-str-alias`](../python/enum-no-str-alias/index.html) finds a string constant set to an enum member. How constants are named and where they live are conventions.

## 3. Ask the object {{ tag("runs") }} {{ tag("convention") }}

Code asks an object a question instead of comparing its state from outside. In miri, for example, a check's outcome answers `passed`, `failed` and `skipped` itself. A caller therefore writes `outcome.passed`. A caller's own comparison of the status with an enum member builds a second answer to the same question, and that copy keeps the old meaning when the outcome's meaning changes.

The same holds for a change of state: move state through its transition. A caller writes `job.finish()` and never `job.status = Status.DONE`. The method does everything that goes with the move, such as releasing a lease, and a direct write skips all of it.

**Enforced by:** three house rules. [`state-compare`](../python/state-compare/index.html) flags a `status`, `state` or `phase` compared from outside its object, at 0. [`state-write`](../python/state-write/index.html) flags the same fields set from outside, at 0. miri-py's own `outcome-status-compare`, also at 0, catches a bare name compared with `OutcomeStatus` as well. For any other field the pattern is a convention, which wayfinder writes down for every enum, model and sentinel.

## 4. One service path for the CLI and the MCP server {{ tag("runs") }}

Each command's work lives in its feature's service. The service takes typed arguments and returns the command's JSON payload as a model. It raises `ServiceError` on failure, reports progress to a `ProgressSink` and never prints. The CLI command only renders the service's result. The MCP tool calls the same service and returns the same payload. A person at the terminal and an agent over MCP therefore get one answer from one code path.

{% call figure(250,
     title="Two front ends over one service layer",
     desc="Two lines start at the left: the CLI for people and the MCP server for agents. A crossed-out link between them shows that neither front may import the other. Both lines meet at one station, the feature's service, and go on to the domain: the feature's engine and the shared core. Nothing may import anything to its left.",
     caption="The one-path layering. Imports run from left to right only. The crossed link is forbidden, and so is any import back to the left.") %}
{{ line("rules", "M80 60H250l52 52H620") }}
{{ line("types", "M80 180H250l52 -52H620") }}
<path class="map-ban" d="M80 74V166"/>
<g class="map-cross"><path d="M71 111l18 18M89 111l-18 18"/></g>
{{ note(100, 125, "never import each other", "") }}
{{ stop(80, 60) }}
{{ stop(80, 180) }}
{{ stop(400, 112, lines=2) }}
{{ stop(620, 112, lines=2) }}
{{ label(80, 18, "CLI", "for people") }}
{{ label(80, 212, "MCP server", "for agents") }}
{{ label(400, 162, "The feature's service", ["typed in, payload model out,", "never prints"]) }}
{{ label(620, 162, "Domain", ["the feature's engine,", "and core"]) }}
{% endcall %}

**Enforced by:** `tests/unit/test_layers.py`. The test reads every module's imports and fails on an edge the wrong way.

## 5. One folder per feature {{ tag("runs") }}

The package is organised by what it does. Each feature in `features/<name>/` holds its service, its CLI, its engine and its MCP tool, and `core/` holds what every feature shares. One feature imports another only along a listed edge. Three of our tools share this layout standard: miri, arghos and wayfinder. A reader who knows one of the three can find their way in the others.

**Enforced by:** `tests/unit/test_layout.py` in miri-py, a test that tags every module with its feature. wayfinder holds the same kind of layers with import-linter contracts.

## 6. Guard clauses over nesting {{ tag("runs") }}

Inside a loop, a skipped case is a guard clause: `if not item.ready: continue`. Three nested `if` statements make a reader hold every condition at once. In that nesting, an edit one indent off changes behaviour while the diff still looks right.

**Enforced by:** the house rule [`nested-if-in-loop`](../python/nested-if-in-loop/index.html), a warning that miri-py holds at 0. The rule cannot tell a guard from real branching, so another repository may need a higher ceiling.

## 7. Small files {{ tag("runs") }}

Agree on a maximum file length for your team, and pick a number you are comfortable with. We use 700 lines, and another team may do better with 400 or 1,000. The important part is to agree on a limit and let a check hold it.

A file near the limit is split by responsibility into a package, and the package re-exports its public names so that callers' imports keep working.

**Enforced by:** `scripts/file_size_audit.py --cap 700` in miri-py, where the number is a setting; wayfinder has its own length check.

## 8. Results instead of exceptions for expected failure {{ tag("convention") }}

An operation that can fail in an expected way returns a result object with fields such as `is_compliant`, `errors`, `warnings` and `suggestions`. The CLI formats that result, and an exception is kept for the unexpected. No check enforces this pattern today.

## 9. One reader for each outside input {{ tag("convention") }}

Each source of outside data has one module that reads it. In miri-py's scoring engine, `context.py` is the single reader of the wheel. A scoring check that needs a new fact adds a property there instead of walking the archive itself. According to `CLAUDE.md`, checks that re-derived the same fact on their own shipped one reachability bug four times.

## 10. Numbers come from the code {{ tag("runs") }} {{ tag("convention") }}

A number that someone has to remember to update will be stale. In miri-py, the count of active checks is one such number. The registry computes that count at run time, and no document states the count by hand. The same idea makes the CI dogfood step print its pinned scores from the variables it asserts. Writing every other count from a tool run is a convention, and this site follows that convention.

## 11. Pin what can change a verdict {{ tag("runs") }}

A tool that decides pass or fail is pinned. Its verdict then changes only in a reviewed pull request. For that reason house-rules pins ast-grep to one version, a repository pins house-rules to a release tag, and each rule carries a revision that forces a re-baseline when it starts to find more. CI pins each third-party action to a commit SHA.

{% call sources() %}
`CLAUDE.md` (code conventions), `src/miri_py/core/service.py`, `miri-framework/src/miri_framework/json_types.py`
`tests/unit/test_layers.py`, `tests/unit/test_layout.py`, `house-rules.toml`, `.house-rules/rules/outcome-status-compare.yml`, `house-rules/src/house_rules/rules/`
`scripts/index_literal_audit.py`, `scripts/dead_constant_audit.py`, `scripts/file_size_audit.py`, `.github/workflows/ci.yml`
`house-rules/pyproject.toml` (the ast-grep pin)
wayfinder: `CLAUDE.md`; arghos: `docs/design/layout-standard.md`
{% endcall %}
