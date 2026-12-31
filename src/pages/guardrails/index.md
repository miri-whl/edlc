---
title: Guardrails: the catalogue
description: A catalogue of the guardrails that run today: the bug or risk each one stops, where it runs, how it is enforced and the evidence that it works. Proposed guardrails are listed apart.
---

# Guardrails: the catalogue

Each guardrail on this page runs today. For each one the entry gives the bug or risk it stops, where it runs, how it is enforced and the evidence behind it.

{% call status() %}
{{ tag("runs") }} Every entry above the last section ran green in miri-py's CI on December 30, 2026. Each one held the number shown. The last section lists the guardrails that are proposed and not yet built.
{% endcall %}

## How a ceiling works

Most of these guardrails hold a number. Such a number is usually a ceiling: the most findings the check allows. The count may fall below its ceiling and never rise above it. When the count falls, the pull request that earned the drop also lowers the ceiling. With a ceiling, a repo can adopt a rule that its old code breaks hundreds of times. From the day of adoption the number only goes down.

{% call figure(300,
     title="A ceiling that only falls",
     desc="A step chart over time. The ceiling starts at the count measured on the day the rule was adopted. The count falls as old code is fixed, and the ceiling steps down after it in the same pull request. One attempt to rise above the ceiling is marked with a cross: the build fails, and the change does not merge.",
     caption="The ratchet. The ceiling is a number in the config file, and the count is what the check finds. The ceiling steps down after the count.") %}
<rect class="map-zone" x="44" y="14" width="680" height="236"/>
<path class="map-axis" d="M44 14V250H724"/>
{{ line("rules", "M50 50H250V100H430V150H590V190H718") }}
{{ line("tests", "M50 66H214V116H394V166H554V206H718") }}
<g class="map-cross"><path d="M470 96l18 18M488 96l-18 18"/></g>
{{ note(498, 110, "a rise above the ceiling fails", "") }}
{{ label(64, 36, "the ceiling, set on adoption", align="start") }}
{{ label(64, 96, "the count", align="start") }}
<text class="muted mid" x="24" y="132" transform="rotate(-90 24 132)">findings</text>
{{ note(384, 272, "pull requests, over time", "muted mid") }}
{{ key(16, 288, "rules", "Ceiling") }}{{ key(126, 288, "tests", "Count") }}
{% endcall %}

A few checks hold a floor instead. Their counts may only rise. The count of declarative rules, for example, stops a rule from turning back into code.

## Types and data

{% call entry("mypy at zero errors") %}
Stops | type errors reaching `main`.
Runs | the commit hook and CI, over both source trees.
Enforced by | a CI step with a ceiling of 0 errors.
Evidence | mypy was once switched off at 392 errors "until type errors are fixed". When it came back on, 209 of its 378 errors turned out to be false, because the Pydantic plugin was not enabled. After the fix the ceiling fell to 0, on September 19, 2026. On December 30 mypy reported no issues in 390 source files.
{% endcall %}

{% call entry("Tests the types already answer") %}
Stops | an `isinstance`, comparison or `in` test that the declared types already answer. Such a test marks code that does not trust its own types.
Runs | the Stop hook and CI.
Enforced by | basedpyright with every rule off except three: `reportUnnecessaryIsInstance`, `reportUnnecessaryComparison` and `reportUnnecessaryContains`.
Evidence | it reports 0 errors today; see the [pyright page](../tools/python/pyright/index.html) for why it sits beside mypy.
{% endcall %}

{% call entry("isinstance on untyped values") %}
Stops | raw JSON walked by hand. Each reader re-checks the shape of a value typed `Any` or `JsonValue`.
Runs | the Stop hook, `make audits` and CI.
Enforced by | `scripts/isinstance_audit.py --ceiling 99`. The script asks basedpyright for the declared type of every tested value.
Evidence | the count was 336 at the start of the type sweep on December 23, 2026, and it was down to 99 a week later.
{% endcall %}

{% call entry("The house rules") %}
Stops | patterns that type checkers accept without a word, such as a bare `dict` annotation or a string constant set to an enum member.
Runs | five points: the edit, the end of a turn, the commit, `make audits` and CI.
Enforced by | `house-rules check`, twelve rules, eleven from house-rules and one of miri-py's own, each held at a ceiling in `house-rules.toml`.
Evidence | each ast-grep rule has a test file of code it must accept and code it must flag. Ten of the twelve counts are at 0. The [house-rules page](../tools/house-rules/index.html) covers the tool, and the [rule catalogue](../tools/house-rules/python/index.html) links to a page for each rule. The next two entries describe the state rules.
{% endcall %}

{% call entry("State compared from outside its holder") %}
Stops | a new state that old code does not know about. Each outside comparison, such as `job.status in {Status.DONE, Status.FAILED}`, repeats part of the list of states. A state added later is missed in every copy, and the type checker reports nothing.
Runs | the same five points as the other house rules.
Enforced by | the house rule [`state-compare`](../tools/house-rules/python/state-compare/index.html), a warning held at 0. It covers fields named `status`, `state` or `phase`. An object that reads its own state is never flagged.
Evidence | the rule has a test file, and it counted 8 comparisons in miri-py on December 26, 2026. All 8 were gone by December 30.
{% endcall %}

{% call entry("State set from outside its holder") %}
Stops | a write that skips the object's own transition method. Whatever else that method does, such as releasing a lease, then never happens.
Runs | the same five points as the other house rules.
Enforced by | the house rule [`state-write`](../tools/house-rules/python/state-write/index.html), a warning held at 0. It finds a plain assignment, `setattr`, `object.__setattr__`, `replace` and `model_copy` on the same three field names. An object that sets its own state is never flagged.
Evidence | the rule has a test file with a case for each of those forms. It counted 0 in miri-py on December 30, 2026.
{% endcall %}

### What the house rules leave to review {{ tag("convention") }}

The two state rules came out of an audit of how objects move between states. That audit also found problems the shipped rules do not cover:

- **No pattern can see it.** One example is a save that picks its own fields. Another is a branch that forgets a state. Both are left to code review.
- **It belongs to one team.** A breach of a team's own workflow kit needs a local rule in that team's repository.

A clean `house-rules check` therefore does not mean that the state handling is right. A reviewer still has to read it.

{% call entry("String literals in lookup position") %}
Stops | a misspelled key, which fails without a sound: the key is absent, the comparison is false and the membership test never matches.
Runs | `make audits` and CI.
Enforced by | `scripts/index_literal_audit.py --ceiling 29`.
Evidence | one such literal read `"installed_package"` where the enum said `"installed"`. Because of that literal, a 241-line branch of a validator never ran.
{% endcall %}

{% call entry("Check ids that resolve") %}
Stops | a check id written wrong. A wrong id makes the lookup miss, and the assertion then passes without testing anything.
Runs | `make audits` and CI.
Enforced by | `scripts/check_id_audit.py`. The script requires every `MIRI-*-NNN` literal to exist in the registry. Its ceilings are 0 in source and 267 in tests.
Evidence | two ids, SEC-002 and SEC-005, matched nothing for as long as they existed.
{% endcall %}

## Structure

{% call entry("One service path for the CLI and the MCP server") %}
Stops | the two front ends drifting apart, as when a server imports a CLI helper and inherits its prints and exits.
Runs | the unit tests at commit and in CI.
Enforced by | `tests/unit/test_layers.py`. The test reads every module's imports with `ast`. A front never imports the other front, the service layer imports neither, and a domain package imports no front and no service.
Evidence | the test fails on any new edge the wrong way.
{% endcall %}

{% call entry("One folder per feature") %}
Stops | one feature spread over many folders, and imports that tangle features together.
Runs | the test suite.
Enforced by | `tests/unit/test_layout.py`, which tags each module with its feature and allows an import between features only along a listed edge.
Evidence | every known exception is listed by name with the step that removes it. An exception that no longer happens fails the test, and that keeps the list current.
{% endcall %}

{% call entry("The framework never imports the product") %}
Stops | the shared engine turning into a private module of one product.
Runs | `make audits` and CI.
Enforced by | `scripts/import_direction_audit.py`.
Evidence | 137 framework modules scanned, 0 forbidden imports.
{% endcall %}

{% call entry("A limit on file length") %}
Stops | a file that has stopped having one responsibility.
Runs | `make audits` and CI.
The limit | each team picks a number it is comfortable with, and a check holds it. Ours is 700 lines, which is a choice and not a rule for everyone.
Enforced by | `scripts/file_size_audit.py --cap 700`, where the number is a setting.
Evidence | our limit was written in `CLAUDE.md` long before anything measured it, and two files drifted to 722 and 713 lines. The largest file today has 691.
{% endcall %}

{% call entry("No constant without an importer") %}
Stops | constants left behind by a rename or a removed feature.
Runs | `make audits` and CI.
Enforced by | `scripts/dead_constant_audit.py`. The script resolves each import to its module instead of matching names.
Evidence | two constants packages declare many of the same names. A sweep by name called dead constants live. That mistake hid 40 of the 344 constants this audit removed. Today 77 constants all have an importer.
{% endcall %}

{% call entry("Checks stay declarative") %}
Stops | a check's verification turning from a shared rule file back into private code.
Runs | `make audits` and CI.
Enforced by | `scripts/declarative_audit.py --floor 49`, a floor that may only rise.
Evidence | each time the floor came down, the CI file records the owner's decision and the reason.
{% endcall %}

## Behaviour and conformance

{% call entry("Tests with a coverage floor") %}
Stops | untested code paths.
Runs | the fast unit tests at commit, the full suite in CI and in `make test-ci`.
Enforced by | pytest with `--cov-fail-under=65`.
Evidence | the floor is a number in `make/test.mk` and in `ci.yml`, run with the same arguments.
{% endcall %}

{% call entry("Tests in random order") %}
Stops | tests that pass only because another test ran first and left something behind.
Runs | every pytest run: the commit hook, `make test`, `make test-ci` and CI. CI also spreads the tests over every core.
Enforced by | pytest-randomly. It shuffles the order on each run. The last line of the run prints the seed, and `--randomly-seed=N` replays that order.
Evidence | turning it on exposed two tests that could not share a run. Later it caught two tests that read build-time files that are not in git; one seed failed both. The [testing page](../testing/index.html) tells both stories.
{% endcall %}

{% call entry("Property tests with generated inputs") %}
Stops | code that works on the inputs its authors wrote and fails on the ones they did not think of.
Runs | {{ tag("runs") }} in every arghos test run. {{ tag("proposal") }} for miri-py and house-rules.
Enforced by | Hypothesis, which generates inputs for a stated property, shrinks a failure to its smallest input and saves it to try first next time.
Evidence | arghos holds its clarity checks to properties such as "the same text gives the same report", and its prompt fence to "no document can close its fence". The [testing page](../testing/index.html) lists them. It also names the places in miri-py and house-rules where a property would help.
{% endcall %}

{% call entry("The dogfood score") %}
Stops | miri-py shipping a wheel that its own standard would fail, and documentation that cites a stale score.
Runs | CI.
Enforced by | a step that builds miri-py's wheel and scores it twice, then asserts pinned results: 98 with 53 points assessed, and 98 with 63 points assessed when examples run.
Evidence | the step prints its numbers from the pins themselves. The comment above that print records why: a printed line once kept stating old numbers for several commits, because a print cannot fail.
{% endcall %}

{% call entry("The conformance map") %}
Stops | a standard check losing its last test while the suite stays green.
Runs | `make audits` and CI.
Enforced by | `scripts/conformance_map_audit.py`. The script pins how many checks in each family a test covers.
Evidence | every check is pinned: 18 of 18 in the surface family, 18 of 18 in the consumer family and 44 of 44 in the CLI family.
{% endcall %}

{% call entry("No public name removed by accident " ~ new("2026-12-30")) %}
Stops | a release that drops a public name nobody agreed to drop.
Runs | CI.
Enforced by | `make compare-release`. It builds the wheel and compares it with the last release. The step fails on a removed name that is not in `scripts/accepted_removals.json`.
Evidence | miri-py dropped names in two releases before this step existed, and nothing said so.
{% endcall %}

{% call entry("The docs site builds clean") %}
Stops | a broken link, or a page dropped from the navigation.
Runs | CI.
Enforced by | `mkdocs build --strict`, the strict mode that turns warnings into a failure.
Evidence | before this step, only whoever happened to build the site locally found those mistakes.
{% endcall %}

## The agent loop

{% call entry("The edit hook and the Stop hook") %}
Stops | an agent adding a violation and moving on before anyone sees it.
Runs | inside the coding agent, after each edit and at the end of each turn. Claude Code is the agent wired today.
Enforced by | `house-rules hook edit` and `house-rules hook stop`, wired in `.claude/settings.json`.
Evidence | `tests/unit/test_house_rules_gate.py` fails if either hook is unwired, or if a hook runs a script instead of the runner. The [Claude Code page](../tools/claude-code/index.html) describes both hooks.
{% endcall %}

## Release and supply chain

{% call entry("A release needs a green commit") %}
Stops | a tag pushed before CI has seen its commit.
Runs | on a tag push.
Enforced by | the first step of `release.yml`. It refuses to release without a passing CI run on that exact commit.
Evidence | version 0.9.0 shipped without one, and a consumer installed it before anyone noticed.
{% endcall %}

{% call entry("The release builds through its own gate") %}
Stops | a wheel that fails a MUST check reaching the release page, and a tag named for a version it does not contain.
Runs | on a tag push.
Enforced by | a check that the tag matches the packaged version, then `miri build --verify`, a score, an SBOM, the advisories and `SHA256SUMS`.
Evidence | the score report and the checksums ship beside the wheel.
{% endcall %}

{% call entry("Pinned actions and read-only workflows") %}
Stops | a moved tag in a third-party action changing what CI runs, and a job with more access than it needs.
Runs | every workflow.
Enforced by | each action pinned to a commit SHA, and `permissions: contents: read` on CI.
Evidence | the workflow files themselves; no test checks the pins yet.
{% endcall %}

## Prose

{% call entry("Documentation checked with arghos " ~ tag("convention")) %}
Stops | pages that read as machine-written, and sentences a reader will misread.
Runs | when an agent or a person loads the `prose-check` skill before editing prose.
Enforced by | nothing automatic yet; no hook or CI step runs arghos in miri-py.
Evidence | every page of this site passes the two free checks. The [arghos page](../tools/arghos/index.html) gives the thresholds.
{% endcall %}

## Proposed guardrails {{ tag("proposal") }}

Audits of the checks in several other repositories led to a written proposal for release and testing rails. None of these proposals is built. They are listed here because they extend the same ideas to work that crosses repositories.

- **One shared runner per check.** One entry point reads each repository's config, and the commit hook, CI and make all call it the same way.
- **Every commit names its work item.** A commit-message hook checks that the trailer names an item that exists, or gives a reason for having none.
- **A doc map.** A commit that touches a mapped code path also touches its document, or says why not.
- **Branch coverage of the diff.** New and changed branches must be covered, because coverage of the whole repository hides an untested new `if`.
- **A mutation report on the release candidate.** A test that survives a flipped `<` runs the code without checking what it does.
- **Schemas compatible both ways.** A field newly required in a response or a request fails the pull request unless the release is a breaking one.
- **Property tests where input is open.** New parsers and anything that reads outside input get a property test with a list of boundaries.
- **Every escaped bug gets a check.** A bug found in production records which guardrail should have caught it.

{% call sources() %}
`.github/workflows/ci.yml` (the comment above each step), `.github/workflows/release.yml`
`make/test.mk`, `pyproject.toml` (`[tool.mypy]`, `[tool.basedpyright]`), `house-rules.toml`, `.claude/settings.json`
`scripts/isinstance_audit.py`, `scripts/index_literal_audit.py`, `scripts/check_id_audit.py`, `scripts/import_direction_audit.py`, `scripts/file_size_audit.py`, `scripts/dead_constant_audit.py`, `scripts/declarative_audit.py`, `scripts/conformance_map_audit.py`, `scripts/removed_names_audit.py`; results read from the CI run on commit `352b6cd`, December 30, 2026
`tests/unit/test_layers.py`, `tests/unit/test_layout.py`, `tests/unit/test_house_rules_gate.py`
`house-rules/src/house_rules/rules/state-compare.yml`, `house-rules/src/house_rules/rules/state-write.yml`, `house-rules/rule-tests/`, `docs/project/house-rules/plan.md` (step H4d); `house-rules check`, run on December 26 and December 30, 2026
The proposed rails come from two internal write-ups, a checks audit and a release coordination proposal, both dated December 22, 2026.
{% endcall %}
