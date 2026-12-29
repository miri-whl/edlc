---
title: Make sure the check runs
description: Lessons on checks that did not run when they should have: hooks that were skipped, folders no gate covered, rules with no check, and a release that CI never saw.
---

# Make sure the check runs

A check protects nothing on the day it does not run. These lessons are about the gaps: a skipped hook, a missed folder, or a rule that never had a check.

## A check that runs only as a commit hook can be skipped

Across the four repositories, the audit found about 30 checks that ran only as commit hooks and had no CI step. A hook is skipped by `--no-verify`, by a `SKIP=` variable, by a clone that never installed the hooks and by an edit made on the web. Among the hook-only checks were the newest ratchets, the ones that had just been tightened.

miri-py had its own version of this. Until December 23, 2026 its commit-hook config had drifted from CI and was not installed in the clone where most commits were made. Its lint hook passed its own ignore list, switching off five rule classes that the project config enforced, and mypy sat commented out long after its error count reached zero.

**The lesson:** CI repeats every check that matters. The earlier copies exist for speed, and a check is real only once CI runs it.

## Gates miss code they were meant to cover

A gate's scope is usually written once, when the code it covers sits in one folder. Several gates in the audit had stopped covering what they claimed. In one repository, six tools never scanned a folder of plugins that the product loads at run time. In another, a hook's file filter named a directory that had held no files for over a year. The code had moved, and commits to it skipped the hook. A multi-line exclude pattern, missing the flag that allows line breaks, was read as one literal string and matched none of thousands of files.

miri-py made the same mistake. Every gate was scoped to `src/`, so a second source tree, `miri-framework/src/`, was checked by nothing but its own tests for nine releases. When mypy was finally pointed at it, the tree held 21 errors nobody had seen. miri-py had also excluded its test folder from Ruff, and that exclusion hid two tests that never ran because a later test of the same name replaced each one.

**The lesson:** when a new folder arrives, revisit every gate's scope. A test that counts what a gate scans catches the gap sooner than a reader does.

## A rule nobody checks is a wish

Between 19 and 37 rule documents in each audited repository had no check behind them. Some were reference notes, and some were real rules that agents and people were expected to follow by memory.

miri-py limits the length of a file, and the team chose 700 lines. That limit was written in `CLAUDE.md` for months before anything measured it, and two files drifted to 722 and 713 lines. The comment on the audit script now reads: "A cap that is not measured is a preference."

**The lesson:** each written rule either gets a check or is marked as a convention. This site tags every pattern one way or the other for that reason.

## A hook gives way, and CI does not

An agent hook that blocks on its own errors stops work for no reason. house-rules' hooks therefore exit 0 on anything they cannot judge, such as input that is not the hook's JSON or a settings file that does not parse. CI treats the same kind of error as exit 2 and a red job.

## The release gate cannot be a subset of CI

miri-py's 0.9.0 was tagged while `main` was behind the tag. CI never saw the tagged commit, and a consumer installed the artifact before anyone noticed. The release workflow now refuses to build until CI has passed on the exact commit the tag names.

{% call sources() %}
An internal audit of checks across four repositories, dated December 22, 2026
An internal release coordination proposal, dated December 22, 2026
miri-py: `.pre-commit-config.yaml` (header), `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `pyproject.toml` (`[tool.ruff.lint.per-file-ignores]`), `scripts/file_size_audit.py`
{% endcall %}
