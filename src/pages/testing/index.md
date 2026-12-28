---
title: Testing: randomness as a guardrail
description: How we use randomness in testing: random test order with pytest-randomly, random inputs with Hypothesis property tests in arghos and a proposal for miri-py and house-rules, a real order-dependent bug, the test levels from unit to end-to-end, and where each test run sits in the lifecycle.
---

# Testing: randomness as a guardrail

A test suite is a guardrail only if a green run means the code works. A suite that runs the same tests in the same order on the same inputs can stay green for the wrong reasons. We add two kinds of randomness on purpose. Random order shakes out tests that lean on each other. Random inputs find the cases nobody thought to write. And a new test has to fail against the old code before we trust it.

{% call status() %}
{{ tag("runs") }} Every pytest call in miri-py and in arghos runs in random order. CI and `make test-ci` also spread the tests over every core. arghos generates random inputs with Hypothesis; for miri-py and house-rules that is a {{ tag("proposal") }}. The habit of proving that a test can fail is a {{ tag("convention") }}; no check enforces it.
{% endcall %}

## Randomness 1: random order

Two tests can share state without anyone meaning them to. One test writes a file, the other reads it, and both pass because they always run in the same order. That is an artificial dependency, and it hides until the order changes. Under parallel workers the order already shifts with the number of cores and the speed of each test.

miri-py makes the order change on purpose. The dev dependency pytest-randomly shuffles the tests on every run. pytest-xdist spreads them over every core with `-n auto`. Nothing in the Makefile or CI turns the shuffle off.

A shuffled failure is useless unless you can repeat it. pytest-randomly prints its seed in the report header, and `-q` hides that header. So `tests/conftest.py` prints the seed again as the last line of the run:

```
test order: --randomly-seed=2758183398

# replay that order on your machine
poetry run pytest tests miri-framework/tests -n auto --randomly-seed=2758183398
```

The pytest settings in `pyproject.toml` back this up. `--strict-markers` makes a misspelled marker an error rather than a test that silently never runs. `--strict-config` does the same for a misspelled setting.

{% call figure(302,
     title="Two runs of the same two tests in different orders",
     desc="In the first run, test A builds some metadata and then test B reads it, and both pass. In the second run, the shuffle puts B first. B finds nothing to read and fails. The run ends by printing its seed, and running pytest with that seed replays the failing order.",
     caption="The shuffle turns a hidden dependency into a failure, and the seed makes that failure repeatable.") %}
{{ note(16, 34, "Seed 1", "area") }}
{{ line("tests", "M130 60H600") }}
{{ stop(130, 60) }}
{{ stop(350, 60) }}
{{ stop(600, 60) }}
{{ label(130, 94, "A runs", "builds metadata") }}
{{ label(350, 94, "B runs", "reads it") }}
{{ label(600, 94, "Both pass", "B leans on A, and nobody can tell") }}
<path class="map-axis" d="M16 136H720"/>
{{ note(16, 164, "Seed 2", "area") }}
{{ line("rules", "M130 236H600") }}
{{ loop("M600 236V200l-10 -10H140l-10 10V208") }}
{{ note(365, 174, "--randomly-seed=2 replays this order on any machine") }}
{{ stop(130, 236) }}
{{ stop(350, 236) }}
{{ stop(600, 236) }}
{{ label(130, 270, "B runs", "fails: nothing to read") }}
{{ label(350, 270, "A runs", "builds metadata, too late") }}
{{ label(600, 270, "The run fails", "its last line prints the seed") }}
{% endcall %}

## What the shuffle caught

Random order and parallel workers came to CI in one change. That change took the test job from about 12 minutes to about 3. Turning them on exposed two tests that could not share a run with the others. One edited miri's own modules and restored them afterwards, and another worker could read a module halfway through that edit. It now works on a copy. The other read whatever wheel was newest in the checkout's `dist/` folder. CI runs the tests before it builds a wheel, and the test skipped there. It now builds its own wheel in a temporary folder.

A third case reached CI later on a pull request. Two tests read miri's own agent metadata. That metadata is generated at build time and is not in git. In CI that metadata existed only if an earlier test on the same worker had generated it. The two tests passed or failed by test order. One run failed both with a `KeyError`, and its printed seed named the order that failed. The fix installs small fixture packages that are tracked in git. Each package holds the data its test asserts on. The file now passes 22 of 22 tests both with that build-time metadata present and without it.

The same mistake had shipped once before in September 2026. Six tests read that build-time folder, so they passed on any machine that had run a build and failed on a clean CI checkout.

The lesson is short: **a test owns its inputs**. It builds or installs what it reads into its own temporary folder. It never reads the developer's build output, the repository's own generated files or another test's leftovers. The comment on `make test-unit` says the same thing from the other side. Because tests write into their own temporary folders, workers never race.

## Randomness 2: random inputs

Random order tests the suite. Random inputs test the code. An example test checks the case its author thought of. A property test states a rule that must hold for every input, and a library generates the inputs. We use Hypothesis for this. It does three things an example test cannot.

- **It generates the cases nobody writes.** Empty files, a heading with no body, a forty-character word, an emoji, text that looks like the code's own markers.
- **It shrinks a failure.** When a property fails, Hypothesis cuts the input down to the smallest one that still fails. That small input is the reproduction to keep as an example test.
- **It remembers a failure.** Hypothesis saves each failing input in a local folder, `.hypothesis/`, and tries it first on the next run. A failure found once comes back until it is fixed.

{% call figure(196,
     title="How a property test finds and keeps a failure",
     desc="Four stations from left to right. A rule states what must hold for every document. Hypothesis generates many documents and runs the rule on each. One fails, and Hypothesis shrinks it to the smallest document that still fails. That example is saved, and a return track shows that the next run tries it first.",
     caption="A property test. arghos runs 60 generated documents per property in its clarity tests.") %}
{{ line("types", "M90 110H450") }}
{{ line("rules", "M450 110H650") }}
{{ loop("M650 110V64l-10 -10H280l-10 10V82") }}
{{ note(460, 38, "the next run tries it first") }}
{{ stop(90, 110) }}
{{ stop(270, 110) }}
{{ stop(450, 110) }}
{{ stop(650, 110) }}
{{ label(90, 144, "1. A rule", ["the same text gives", "the same report"]) }}
{{ label(270, 144, "2. Generate", ["60 documents,", "each one checked"]) }}
{{ label(450, 144, "3. One fails", ["shrink it to the", "smallest that fails"]) }}
{{ label(650, 144, "4. Save it", "the reproduction") }}
{% endcall %}

### How arghos uses property tests {{ tag("runs") }}

arghos checks prose, and its input is any document a person might write. It has Hypothesis as a dev dependency. Its comment there calls the inputs "generated documents no one would think to write by hand".

Its test helpers build two kinds of input, because they find different failures. Raw text is anything a file might hold, and it finds crashes. Generated documents are prose-shaped Markdown built from real words and sentence parts. They reach the rules, because random characters almost never form a passive clause or a heading. Against both, the clarity checks must hold these properties:

- No rule raises an error, on any text.
- The same text gives the same report.
- Every finding quotes text that is in the document, and names a line inside it.
- Extra blank lines between blocks change no finding.
- Adding a clean paragraph leaves the other sentences' findings alone.
- A sentence is judged the same alone or after a heading.

A second file tests the fence arghos puts around a document before a model reads it. The generator mixes ordinary text with forgeries of the fence's own markers. Whatever a document holds, it must not close its fence or forge a label, and a set of documents must read back as exactly those documents. That is a guard against prompt injection, tested with inputs written to break it.

### Where Hypothesis would help here {{ tag("proposal") }}

miri-py and house-rules have no Hypothesis dependency and no property tests today. Each place below exists in the code. The first five have example tests, and a property would cover the inputs those examples miss. The escaping has no test of its own; one annotation test passes through it without a character that needs escaping.

{% call table("Code", "What it does", "The property") %}
`Foreign` models in `miri-framework` | Read JSON written by the program under judgement, field by field. A field that does not read is kept aside as a finding. | For any JSON object, reading never raises for a bad field. A good field reads the same whatever junk the other fields hold.
`render_signature` in miri-py's generator | Writes a call signature for the published code index. | For any list of parameters, the rendered text parses as Python and names the same parameters in the same order.
`_traced_lines` in house-rules | Traces each unchanged line of a file to its line in an older copy, for `--base` and the edit hook. | Traced lines keep their order and hold the same text in both copies. An unchanged file traces every line to itself.
`new_findings` in house-rules | Decides which findings an edit added. | An unchanged file adds no finding. Moving a block of code adds none either.
`_verdict` in house-rules | Judges a rule's count against its ceiling. | The verdict is over exactly when the count is above the ceiling and the revisions match. Lowering the count never turns a pass into a fail.
`_escape` in house-rules | Escapes text for a GitHub annotation line. | For any text, the result holds no raw line break, and undoing the escapes gives the text back.
{% endcall %}

The first two touch what miri publishes and what it reads from other programs. A case missed there reaches users. The house-rules rows are small pure functions. They are the cheapest place to start.

## The levels of testing

miri-py's tests sit in three folders and run as one suite. The levels below describe what each kind of test touches.

{% call table("Level", "Where", "What it exercises") %}
Unit | `tests/unit`, `miri-framework/tests` | One function or class, with its inputs built in the test. About 290 test files.
Integration | `tests/integration` | Several parts together on real inputs: real wheels built from fixtures, golden outputs, the MCP server through a real client, the CLI and the full generation pipeline. 17 test files.
Architecture | `tests/unit/test_layers.py`, `test_layout.py`, `test_house_rules_gate.py`, `test_ci_parity.py` | The shape of the code and of the gates themselves, described below.
{% endcall %}

The integration folder holds the tests most worth knowing about:

- `test_python_fixture_goldens.py` scores the standard's own fixture packages against the findings each one should produce. It caught a bug in one of miri's checks.
- `test_mcp_contract.py` checks that each MCP tool returns exactly what its command prints with `--json`. That is the rule of one service path for the CLI and the MCP server, tested from the outside.
- `test_mcp_serves_miri_itself.py` serves miri-py's own repository and asks the server to write into the rules that decide a score. The server must refuse.
- `test_real_wheel_corpus.py` scores eight published wheels, from 11 KB to 16 MB, pinned by URL and SHA-256. It pins behaviour rather than scores. The wheels are fetched by `make test-real-wheels`, and the tests skip with a hint when they are absent.

### Tests that check the code's shape and the gates

Some tests check no behaviour at all. They hold the architecture and the guardrails in place.

- `test_layers.py` fails if a service imports a front end, or if a domain package imports a front end or a service.
- `test_layout.py` tags every module with the feature it serves and holds the import rules between features.
- `test_house_rules_gate.py` reads CI, `make audits` and the agent hooks. It fails when one of them drifts, for example a gate that names a deleted script or a Stop hook that holds a different ceiling than CI.
- `test_ci_parity.py` reads `ci.yml` and `make/test.mk` and fails if `make test-ci` stops matching CI's test job. Editing one file without the other fails the build.

### End-to-end testing: what we have and what we lack

miri-py is a command-line tool and an MCP server. It has no web front end. End-to-end here means driving a real `miri` process, or a real transport, the way a user or an agent would. By that measure the suite has a few end-to-end tests and many tests that stop just short of it.

- **End to end today.** `test_mcp_http.py` starts `miri serve --http` as its own process on a loopback port. Plain HTTP requests check that it refuses a missing token, a wrong host and a foreign origin. Then the MCP SDK's HTTP client lists and calls the tools. `test_plugin_bindings.py` runs `miri trigger` as a separate process. CI's dogfood step builds miri-py's own wheel with the real CLI and scores it against pinned results.
- **Just short of it.** `test_cli.py` runs commands through Click's test runner inside the test process, not as a separate program. `test_mcp_contract.py` and `test_mcp_serves_miri_itself.py` use the SDK's in-process client over memory streams. `test_full_pipeline.py` chains the parser, the builders and the schema check in code, without the CLI.
- **Not covered.** There are no browser tests; the tests import neither Playwright nor Selenium. No test installs miri-py's built wheel in a clean environment and runs its commands. The release workflow installs it there only to list its dependencies for the SBOM. The real-wheel corpus is not fetched in CI, so those tests skip there.

## Proving a test can fail {{ tag("convention") }}

A test that has never failed proves little. It may test nothing, or test the wrong thing. So when we add a test for a bug, we check that it fails against the old code before we trust it.

No check enforces this, but the commit history shows it at work. One fix says its two new tests "both fail without the fix". Another adds a guard that "fails if the enum fix is reverted". A refactor recorded a golden of every check's verdict first. Then it changed one severity default on purpose to show the golden would notice. The [`/falsify`](../skills/falsify/index.html) command asks for the same thing as a control: show that the mechanism fails where it should, not only that it passes where you expected.

Some test files pair each bug test with a control test that checks the good case still works. In `test_a_rating_nobody_gave_is_not_zero.py`, one test checks that a missing rating no longer reads as zero. Its control checks that a real 8 out of 10 still reads as 80 per cent.

## Where the tests run

The tests run at three points in the [lifecycle](../lifecycle/index.html), and the runs are not equal. Only CI and `make test-ci` run the whole suite.

{% call table("Where", "Command", "What it leaves out") %}
Commit hook | pytest on `tests/unit` without the slow tests or coverage | slow tests, integration tests, the framework's tests, coverage
`make test` | the fast unit tests in parallel, then the integration tests one at a time with coverage | slow unit tests and the coverage floor
`make test-ci` | the same command CI runs, after building the fixture wheels | nothing, but it warns when your Python is not 3.11
CI | every test, slow ones included, `-n auto`, coverage at least 65 per cent, Python 3.11 | nothing
{% endcall %}

The gaps have cost us. The comment above `make test-ci` says that skipping slow tests "has let a red CI through". It names a second gap too: a pull request failed in CI on a signature that only Python 3.11 reports. So the rule before a push is `make test-ci`, not `make test`.

The [guardrail catalogue](../guardrails/index.html) lists random test order, property tests and the coverage floor as separate entries.

{% call sources() %}
`pyproject.toml` (`[tool.pytest.ini_options]`; the pytest-randomly and pytest-xdist dev dependencies)
`tests/conftest.py` (`pytest_terminal_summary`, which prints the seed)
`make/test.mk` (`test`, `test-unit`, `test-integration`, `test-ci`, `test-real-wheels`), `Makefile` (the test folders), `.pre-commit-config.yaml` (hook `pytest-fast`), `.github/workflows/ci.yml` (steps "Test with coverage" and the dogfood step)
Commits `5ce184b` (parallel and random order), `1c856f8` (the order-dependent pair), `2e46a7d` (the September case)
Commits `b6bc6e1`, `79b4a6d` and `8c0d67a` (tests proved against the old code); `.claude/commands/falsify.md`, step 4
arghos: `pyproject.toml` (the `hypothesis` dev dependency and its comment), `tests/unit/clarity_rules/test_properties.py`, `tests/unit/clarity_rules/text_strategies.py`, `tests/unit/test_fence.py`
`miri-framework/src/miri_framework/foreign.py`, `src/miri_py/features/generate/engine/api_index.py` (`render_signature`), `house-rules/src/house_rules/history.py` (`_traced_lines`, `new_findings`), `house-rules/src/house_rules/check.py` (`_verdict`, `_escape`), `house-rules/tests/test_check_base.py`
`tests/unit/mcp/test_a_cap_says_how_much_it_cut.py`, `tests/unit/linter/test_a_rating_nobody_gave_is_not_zero.py`
`tests/unit/test_layers.py`, `tests/unit/test_layout.py`, `tests/unit/test_house_rules_gate.py`, `tests/unit/test_ci_parity.py`
`tests/integration/`: `test_mcp_http.py`, `test_plugin_bindings.py`, `test_cli.py`, `test_mcp_contract.py`, `test_mcp_serves_miri_itself.py`, `test_full_pipeline.py`, `test_python_fixture_goldens.py`, `test_real_wheel_corpus.py`; `tests/support/mcp_client.py`
{% endcall %}
