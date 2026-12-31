---
title: How to contribute
description: How to help with the EDLC site: report a mistake, share a lesson from your own team, propose a guardrail, or change a page. Covers the local setup, the checks and what happens to a pull request.
---

# How to contribute

EDLC is an open source project under the MIT license. You can help by correcting a mistake, sharing what your own team learned about guardrails, or changing a page yourself.

## Ways to help

{% call table("You have", "What to do") %}
A question or an idea | Email [miri@patitur.com](mailto:miri@patitur.com) or [open an issue](https://github.com/miri-whl/edlc/issues)
A mistake to report | Open an issue with the page, the sentence and what you found instead
A lesson from your own team | Open an issue that says what went wrong, how you noticed and what stops it now
A new house rule, or a false alarm in one | Open an issue in [miri-py](https://github.com/miri-whl/miri-py/issues), where the rules live
A change to a page | Follow the steps below and open a pull request
{% endcall %}

You don't need to write code to help. A claim that turned out to be wrong is one of the most useful things you can send, because this site is only worth reading if its claims hold.

## Change a page

You need git, make, and Python 3.11 or newer. The first command that builds the site installs the rest into a `.venv` folder.

1. Fork [the repository](https://github.com/miri-whl/edlc), clone your fork and create a branch.
2. Run `make hooks` once. Git then checks your work at each commit and push.
3. Run `make site` and open the address it prints.
4. Edit the page under `src/pages/`. Pages are written in Markdown.
5. Say what changed in `src/changes.toml`. That file makes the [changelog](../changelog/index.html) and places the "New" and "Updated" pills.
6. Run `make build` and refresh the browser.
7. Commit `src/` and `docs/` together, push, and open a pull request.

For a large change, open an issue first, so that nobody spends a week on a page we can't use.

Every page starts with a title and a description. The rest is Markdown, with a few macros for what Markdown does badly:

{% raw %}
```
---
title: Ruff
description: What Ruff checks for us, and how we configure it.
---

# Ruff: lint and format

Ruff checks our Python and formats it.

{% call table("Command", "What it does") %}
`ruff check` | Finds mistakes
`ruff format` | Lays out the code
{% endcall %}
```
{% endraw %}

[CONTRIBUTING.md](https://github.com/miri-whl/edlc/blob/main/CONTRIBUTING.md) has the full guide to pages, macros and figures.

## What we ask of every claim

- **Measure it.** A number comes from running the tool, with the date you ran it.
- **Tag it.** Say whether it {{ tag("runs") }} today, is a {{ tag("proposal") }}, or is a {{ tag("convention") }} that no check enforces.
- **Show where it comes from.** Each page ends with its sources.
- **Keep private things out.** Name no company, person or private repository, and include no local path.

You may use a coding agent, as we do. Read what it wrote before you send it, because you answer for it.

## What happens to your pull request

{% call table("Check", "When it runs", "What it needs") %}
`docs/` matches `src/` | At your commit and push, and in CI | Nothing more
The links work | At your push, and in CI | Nothing more
The prose reads well | At a maintainer's push | [arghos](../tools/arghos/index.html), which is not public yet
{% endcall %}

You can't run the prose check without arghos, so `make lint` skips it and says so. A maintainer runs it on your branch and tells you what it found. Then a maintainer reviews the change and merges it.

{% call sources() %}
EDLC: `CONTRIBUTING.md`, `LICENSE`, `.pre-commit-config.yaml`, `.github/workflows/site.yml`, `make/`
{% endcall %}
