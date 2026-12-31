---
title: Python tools
description: The tools we use that check only Python: Ruff for lint and format, mypy and pyright for types, and the Python house rules.
---

# Python tools

These tools read only Python. The other tools, such as ast-grep and arghos, work on more than one language or on something other than code.

{% call status() %}
{{ tag("runs") }} Each tool in the table runs today, in the commit hook, in CI or in both. The page for each tool names the version and the date it was measured.
{% endcall %}

{% call table("Tool", "What it does", "How we hold it") %}
[Ruff](ruff/index.html) | Lints and formats the code | No findings, and no file left unformatted
[mypy](mypy/index.html) | Checks types | Zero errors
[pyright](pyright/index.html) | Checks types a second time, for what the mypy setup leaves out | Zero in miri-py, through its fork basedpyright; a baseline per source tree in a larger service
[pytest](../../testing/index.html) | Runs the tests, in a new random order each time | Every test passes
[Our Python rules](../house-rules/python/index.html) | Find patterns that a type checker accepts and we do not want | A ceiling per rule that may only fall
{% endcall %}

The last two have their pages elsewhere on this site. The tests have a section of their own, and our rules run on ast-grep and ship with house-rules.

The problem decides which tool to use.

- **Layout, imports or a known bad habit.** Ruff probably has a rule for it already.
- **A wrong type, or a value that may be `None`.** Use mypy or pyright.
- **A pattern that is legal Python and correctly typed, and still unwanted.** Write a [house rule](../ast-grep/index.html#where-a-new-rule-belongs).

A clean result from any of them depends on its settings. The [pyright page](pyright/index.html) shows one mypy option that hides two real mistakes in a file of about 30 lines. Keep the settings in the repository, and have the commit hook and CI read the same ones. The lesson [Keep one copy of each check](../../lessons/one-check/index.html) shows what goes wrong when each caller passes its own flags.

{% call sources() %}
The pages for each tool list their own sources
{% endcall %}
