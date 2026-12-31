---
title: Checks we wrote for one codebase
description: The custom quality checks that run on a large Python service, what each one catches that Ruff, mypy and pyright do not, and the bugs that led to some of them.
---

# Checks we wrote for one codebase

Ruff, mypy, pyright and Bandit run on this codebase, and they miss some things we care about. These are the checks we added. Most of them are short Python scripts that read the syntax tree. Agents write much of the code here, and many of these checks stop habits that agents repeat.

{% call status() %}
{{ tag("runs") }} Read from the hooks, CI steps and config of one Python service and its client library on December 30, 2026. We read the files and did not run the checks for this page. The code is private and these scripts are not published. The [house-rules](../house-rules/index.html) package holds the rules that we share.
{% endcall %}

## Types and data

{% call table("Check", "What it catches", "Why the standard tools miss it") %}
Loose types | `Any` in an annotation, and the `hasattr` and `getattr` probes that follow from it | A type checker accepts `Any` everywhere
Data shapes | A bare `dict` or `list` stored where a named type belongs | `dict[str, int]` is fully typed, so a type checker accepts it
Records taken apart | Two or more fields of one record passed to a call one by one | Two swapped fields of the same type still type-check
None as a value | Each comparison with `None` and each optional annotation, as two counts | Both are legal, and each one adds a branch for every caller
Pydantic misuse | `hasattr` or `getattr` on a model that declares its fields | The code runs, and a misspelled field name gives a default
{% endcall %}

The third check has a shared version, the house rule [record-spill](../house-rules/python/record-spill/index.html).

## Strings and names

{% call table("Check", "What it catches") %}
Unnamed strings | A string constant written inline that should have a name
Enum candidates | Constants that share a prefix, or an `if` chain that compares one variable with several strings
Repeated value strings | The same literal used as a value three or more times across two or more files
{% endcall %}

We added the third because the first two missed a common case. Neither saw a literal passed as a keyword argument, such as `action="create"`, or one compared with `==`. A typing mistake there gives a wrong message or a branch that never runs, and no error.

## Size and noise

{% call table("Check", "What it catches") %}
Code smells | Functions over 50 lines, more than 5 parameters, nesting deeper than 4 levels, and files over 700 lines
Suppression comments | A function with three or more comments that switch a checker off
Docstrings | A missing or incomplete docstring
Logging style | An f-string or `%` formatting in a log call
{% endcall %}

The suppression check guards the others. An agent that cannot satisfy a checker may silence it, and three silenced lines in one function usually mean the design needs another look.

The limits are this team's choice. Pick your own, and then [measure them](../../lessons/checks-that-run/index.html#a-rule-nobody-checks-is-a-wish).

## Structure

{% call table("Check", "What it catches") %}
Import contracts | An import that crosses a layer the wrong way, held by import-linter with eight contracts
API and database boundary | Database code in the API layer, including calls on a session that no import shows
Client drift | A parameter the API gained that the hand-written client does not pass on
Model version | A change to a prediction model without a new version number, which would serve old results as current
{% endcall %}

## Checks that came from one bug

Each of these three was written after a bug that every other check had passed.

{% call entry("Filters that never reached the query") %}
The bug | Seven search methods built a filtered query and then called the paginator without it. Each returned the full list.
Why tests missed it | Most of the methods had no test. A lost filter also returns more rows, so a test that looks for the row it added still finds it.
The check | It flags a function that filters a query and calls the paginator without passing that query.
{% endcall %}

{% call entry("Two logging setups") %}
The bug | A second module replaced the logging configuration at every startup. Log levels set for each component were lost.
Why it went unnoticed | No error was raised. The logs came out in another module's format.
The check | Only one named module may configure the root logger.
{% endcall %}

{% call entry("Imports outside the main folder") %}
The bug | A refactor moved 42 modules. Startup scripts in another folder still imported the old paths, and two hotfixes in a row shipped broken.
Why checks passed | Every hook that understood imports looked only at the main folders.
The check | Every import of the service's own code, in any script, shell file or YAML file, must name a file that exists.
{% endcall %}

**The lesson:** when a bug passes every check, ask what the checks could not see, and write the smallest check that sees it. A test for the one bug would not have found the other six search methods.

## Where they run

Most of these checks hold a count that may only fall, with one number for the service and one for its client library. [Keep a ratchet honest](../../lessons/ratchets/index.html) explains why there are two.

{% call table("Where", "Checks") %}
Commit hook and CI | Loose types, records taken apart, None as a value, Pydantic misuse, all strings and names, all size and noise, import contracts, the API boundary and the model version
CI only | Client drift
Commit hook only | Data shapes, and the three checks that came from one bug
{% endcall %}

The last row is a gap. A commit hook can be skipped, and [our own lesson](../../lessons/checks-that-run/index.html#a-check-that-runs-only-as-a-commit-hook-can-be-skipped) says CI should repeat every check that matters.

## Standard tools beside them

{% call table("Tool", "What it does here", "Where it runs") %}
Bandit | Finds common security mistakes, held at zero | Commit hook and CI
import-linter | Holds the layer contracts | Commit hook and CI
yamllint and yamlfix | Check and format YAML | Commit hook
osv-scanner | Finds dependencies with known vulnerabilities | CI
jscpd | Finds copied code for a report; see [Commonality](../../lessons/commonality/index.html) | By hand
{% endcall %}

{% call sources() %}
The service's commit-hook config, CI workflows, baseline file and check scripts, read on December 30, 2026
The notes at the top of each check script, for the three bugs and the reasons
{% endcall %}
