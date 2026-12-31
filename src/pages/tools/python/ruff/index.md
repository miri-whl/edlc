---
title: Ruff: lint and format
description: How we use Ruff for linting and formatting, where its configuration lives, which callers run it and what went wrong when callers ran it differently.
---

# Ruff: lint and format

Ruff lints and formats miri-py's Python code. Its configuration lives in one place, `pyproject.toml`, and the commit hook and CI run the same two commands against it.

{% call status() %}
{{ tag("runs") }} Ruff 0.6.9. On December 24, 2026 both commands passed over the two source trees: all checks passed, and 405 files were already formatted.
{% endcall %}

## What Ruff does here

Ruff does the work of several older tools at once. miri-py selects ten rule prefixes in `[tool.ruff.lint]`:

{% call table("Code", "Family", "What it catches for us") %}
`E`, `W` | pycodestyle | Style errors and warnings
`F` | Pyflakes | Unused imports, undefined names, unused variables
`UP` | pyupgrade | Old syntax for Python 3.11
`B` | flake8-bugbear | Likely bugs, such as a loop variable that is never used
`SIM` | flake8-simplify | Code that has a simpler equivalent
`I` | isort | Import order
`ANN` | flake8-annotations | Missing type annotations
`S` | flake8-bandit | Security smells
`C4` | flake8-comprehensions | Comprehensions written the long way
{% endcall %}

The ignore list has two parts. The first part holds deliberate choices, each with a comment, such as allowing `assert` in tests. The second part is marked "tracked style debt (burn down; do NOT add new violations)": six codes, including long lines and missing annotations in legacy code. The tests have their own short list of per-file exceptions.

## Who runs it

{% call figure(226,
     title="One configuration, several callers",
     desc="pyproject.toml holds Ruff's configuration. Three callers read it: the commit hook, CI and the make targets. The commit hook and CI run ruff format --check and ruff check over the two source trees. The make targets also cover the test folders.",
     caption="Every caller reads one config. The make targets scan more paths than the gates do; see the note below.") %}
{{ line("types", "M150 84H290l44 -44H470") }}
{{ line("tests", "M150 100H470") }}
{{ line("release", "M150 116H290l44 44H470") }}
{{ stop(150, 84, lines=3) }}
{{ stop(470, 40) }}
{{ stop(470, 100) }}
{{ stop(470, 160) }}
{{ label(150, 152, "pyproject.toml", "[tool.ruff], the one config") }}
{{ label(494, 36, "Commit hook", "src trees", align="start") }}
{{ label(494, 96, "CI", "src trees", align="start") }}
{{ label(494, 156, "make targets", "src and test trees", align="start") }}
{{ note(16, 216, "The same rules everywhere; one caller scans a wider set of paths.", "muted") }}
{% endcall %}

The commit hook and CI run the same two commands:

```
poetry run ruff format --check src/ miri-framework/src/
poetry run ruff check src/ miri-framework/src/
```

For fixing, `make ruff-fix` and `make format-fix` apply Ruff's fixes. The house-rules package has its own Ruff configuration with the same ten prefixes and the same pinned version, 0.6.9.

One difference between the callers turned up while writing this page. The make targets scan the test folders as well as the source trees, and on December 24, 2026 `ruff format --check` over that wider scope reported one test file that would be reformatted. The gates do not scan that folder and passed. The fix is small, but the difference itself is a failure from our [lessons](../../../lessons/one-check/index.html#one-tool-scored-several-ways): one tool, called with different scopes.

## What the history taught us

Three Ruff mistakes are recorded in miri-py's own config comments, and each one hid real defects.

- **A hook with its own ignore list.** Until December 23, 2026 the commit hook passed its own list of ignored codes. That list switched off five classes the project config enforced: unused imports, undefined names, unused variables, bare `except` and unused loop variables.
- **Tests excluded from lint.** The test folder sat in the exclude list, so `ruff check src tests` reported clean while checking no test at all. It hid two tests that never ran, because a later test of the same name replaced each one. It also hid a `pytest.raises(Exception)`, a bare `except` and sixteen results computed and never asserted on.
- **A scope written for one folder.** Every gate was scoped to `src/`. When the framework moved to `miri-framework/src/`, nothing but its own tests checked it for nine releases.

## What Ruff cannot do for us

Ruff has no interface for third-party rules, and a rule specific to our code cannot live inside it. That gap is why our house rules are ast-grep rules, held by house-rules. A rule Ruff already has is always the first choice; the [ast-grep page](../../ast-grep/index.html) shows the order in which we look.

{% call sources() %}
`pyproject.toml` (`[tool.ruff]`, `[tool.ruff.lint]`, `[tool.ruff.lint.per-file-ignores]`), `house-rules/pyproject.toml`
`.pre-commit-config.yaml`, `.github/workflows/ci.yml` (step "Lint (ruff)"), `make/lint.mk`, `Makefile` (`LINT_PATHS`)
`ruff check` and `ruff format --check`, run on December 24, 2026 over both scopes
`docs/project/house-rules/explained.md`, section 2 (at commit `58d07bd`)
{% endcall %}
