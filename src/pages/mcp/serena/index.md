---
title: Serena: editing Python by symbol
description: How we use the Serena MCP server to find, edit and rename Python by symbol, the hooks that keep an agent on it, what it cannot see, and the six-step refactoring cycle we built around it.
---

# Serena: editing Python by symbol

Serena lets a coding agent find, edit, rename and delete Python by symbol, where a text search sees only words. We set it up in miri-py so that every clone gets the same configuration, proved that it works before trusting it, and built tools for what it cannot do.

{% call status() %}
{{ tag("runs") }} In miri-py, as of December 30, 2026. The `serena` commands and the first three `refactor` commands are in house-rules 0.3.0. arghos uses Serena with a guard script of its own, and no other repository uses these commands yet.
{% endcall %}

## What Serena is

[Serena](https://github.com/oraios/serena) is a public MCP server from Oraios. It asks a language server, the kind of program an editor uses, which class an attribute belongs to and which calls are real. We use version 2.1.0. The application is under GPL-3.0-or-later.

It starts its own language server, pyright unless told otherwise. The Python extensions in VS Code or Cursor therefore have no effect on it.

## It can fail without saying so { #prove-it-first }

When Serena's language server runs outside the repository's `.venv`, it cannot resolve the installed packages. It then leaves callers out of its answer and reports no error. An agent that trusts that answer may delete code that is still in use.

So the setup asks Serena a question we already know the answer to. Each repository names one method and one file that calls it:

```
[serena]
method = "LintReport/timed"
file = "miri-framework/src/miri_framework/reporting/lint_report.py"
caller = "src/miri_py/features/score/service/score.py"
```

`house-rules serena setup` starts a fresh Serena and asks who calls that method. Only when Serena names the right file does the setup turn the hooks on.

## The hooks that keep the agent on it { #the-hooks }

Telling the agent to use Serena was not enough, so a hook now enforces it. The guard hook runs before `Edit`, `Write` and shell commands. It refuses a change to a Python file that already exists, including one made with `sed -i`, and its message names the Serena call to use.

{% call figure(236,
     title="How a change to existing Python reaches a commit",
     desc="A short line runs from the built-in edit tools to the guard hook and ends there. The guard sends the agent down to a second line, which starts at a Serena edit and stops at the edit hook, the Stop hook, and commit and CI. A return track leads from each of those three checks back to the Serena edit when a check fails.",
     caption="A built-in edit of existing Python goes no further than the guard. The house rules then check the Serena edit at three points.") %}
{{ line("rules", "M80 70H250") }}
{{ line("types", "M250 150H650") }}
{{ loop("M250 80V122", agent=true) }}
{{ loop("M650 160V190l-10 10H260l-10 -10V178", agent=true) }}
{{ loop("M390 160V190l-10 10M520 160V190l-10 10", agent=true, arrow=false) }}
{{ note(450, 224, "a check fails: fix it through Serena") }}
{{ stop(80, 70) }}
{{ stop(250, 70) }}
{{ stop(250, 150) }}
{{ stop(390, 150) }}
{{ stop(520, 150) }}
{{ stop(650, 150) }}
{{ label(80, 40, "Edit, Write, sed") }}
{{ label(250, 40, "Guard hook") }}{{ note(272, 75, "refuses, and names the Serena call", "muted") }}
{{ label(222, 155, "Serena edit", align="end") }}
{{ label(390, 126, "Edit hook") }}
{{ label(520, 126, "Stop hook") }}
{{ label(650, 126, "Commit, CI") }}
{% endcall %}

Four hooks work together:

{% call table("Hook", "When", "What it does") %}
`serena guard` | Before an edit or a shell command | Refuses a change to existing Python that goes around Serena
`serena remind` | Before every tool call | Suggests Serena at the third read or search of Python in a row
`hook edit` | After an edit, Serena's included | Blocks a change that adds a house-rule finding
`hook stop` | At the end of a turn | Runs the house rules and the type gates
{% endcall %}

The guard allows new files, files that are not Python, and the worktrees that agents use. The two `serena` hooks do nothing until the setup has passed in that checkout, so nobody needs Serena to work on miri-py.

### The gap we closed { #the-gap-we-closed }

The edit hook in house-rules 0.2.0 did not see a Serena edit. It started only after `Edit`, `Write` and `MultiEdit`, and it needed the name of the changed file. Serena's default interface runs Python code and names no file.

In 0.3.0 the hook can also judge a tool that names no file. It then checks each file that differs from the last commit and was written in the past minute. The repository adds Serena's tool to the hook's `matcher` in `.claude/settings.json`. We gave both versions the same bad change on a scratch project:

{% call table("Edit hook", "Made with `Edit`", "Made through Serena") %}
house-rules 0.2.0 | Blocked | Let through
house-rules 0.3.0 | Blocked | Blocked
{% endcall %}

We wrote the hook's input by hand for this test, on the code that became 0.3.0. arghos has upgraded to 0.3.0, but its settings do not name Serena's tool yet. There the Stop hook is still the first check to see a Serena edit.

## What Serena cannot see { #what-it-cannot-see }

"Serena found no callers" does not mean that the code is unused. Some callers name Python as text, and a language server does not read text:

- a template that reads an attribute
- a test that patches by path, such as `@patch("app.report.render")`
- a settings file that names a function, such as a plugin list
- a validator or visitor method that a framework calls by its name

Before a delete or a rename, the agent also searches for the bare name in every file type with `git grep -nw`. {{ tag("convention") }} The skill asks for this search, and no check enforces it.

## The tools we added

Serena 2.1.0 has no call that shows a class's family tree with its free language servers, and none that moves a file. [Pyrefly](https://pyrefly.org), a free type checker, can do both, so we call it directly. It also finds calls that go through a protocol, which pyright missed in our comparison. The commands live in [house-rules](../../tools/house-rules/index.html), our shared package.

{% call table("Command", "What it does") %}
`house-rules serena init` | Writes the shared settings, hooks and skill, once per repository
`house-rules serena setup` | Prepares one checkout, proves that Serena finds the known caller, then turns the hooks on
`house-rules serena check` | Asks the same question and changes nothing
`house-rules refactor uses` | Lists every use of a function, class or method, including calls through a protocol
`house-rules refactor tree` | Lists the classes built on a class
`house-rules refactor move` | Moves a file and fixes its imports. It only shows the plan until you add `--apply`
`house-rules refactor unused` | Lists the functions, methods, classes and constants that nothing uses. Next release
`house-rules refactor report` | Ranks the files to refactor first, with the reasons. Next release
`house-rules refactor outside` | Lists the data classes whose logic is written outside them. Next release
{% endcall %}

A skill, `serena-refactor`, tells the agent which tool fits which job. Serena is for renames, deletions and common names such as `failed`. Pyrefly is for moves and family trees. Plain grep is for a unique name, or one in Markdown or a template.

## The refactoring cycle

A refactor changes how code is written and leaves what it does alone. Six steps help us choose one worth doing and then show that nothing else changed. Each target gets its own commit.

{% call figure(176,
     title="The six steps of a refactor",
     desc="Six stations from left to right: pick, map, record, change, prove and lock. A short return track leads from prove back to change when the output differs. A long return track leads from lock back to pick for the next target.",
     caption="The recording from step 3 is what makes step 5 a proof.") %}
{{ line("types", "M62 116H672") }}
{{ loop("M550 106V80l-10 -10H438l-10 10V88", agent=true) }}
{{ loop("M672 106V42l-10 -10H72l-10 10V88") }}
{{ note(367, 20, "next target, next commit") }}
{{ note(489, 60, "output differs: fix it") }}
{{ stop(62, 116) }}
{{ stop(184, 116) }}
{{ stop(306, 116) }}
{{ stop(428, 116) }}
{{ stop(550, 116) }}
{{ stop(672, 116) }}
{{ label(62, 150, "1. Pick", "by evidence") }}
{{ label(184, 150, "2. Map", "the callers") }}
{{ label(306, 150, "3. Record", "today's output") }}
{{ label(428, 150, "4. Change", "with Serena") }}
{{ label(550, 150, "5. Prove", "same output") }}
{{ label(672, 150, "6. Lock", "lower a limit") }}
{% endcall %}

1. **Pick** the target from evidence, such as its length, its complexity and how often it changes.
2. **Map** its callers, and the places that name it as text.
3. **Record** what the code outputs today for real inputs. Check that those runs succeeded.
4. **Change** it through Serena, and add tests.
5. **Prove** that the new output matches the recording, then run every check.
6. **Lock** the gain by lowering a limit, so the problem cannot come back.

## The first full run

The first target was `_render_symbols`, a function of 336 lines that prints part of miri-py's command-line output. A ranking by length found it. The house rule we had been following never pointed at it.

{% call table("Measure", "Before", "After") %}
Highest complexity in that section | 33 | 4
Highest complexity in the repository | 33 | 23
{% endcall %}

- **The output did not change.** We rendered 757 real inputs at two widths. All 1,514 outputs matched byte for byte.
- **The comparison can fail.** We broke one marker on purpose, and 726 outputs changed.
- **The limit holds the gain.** After this run, Ruff failed on any function with a complexity over 23. Later splits lowered that limit to 18.

The refactor shipped in miri-py 0.14.0. A new house rule, [`complex-function`](../../tools/house-rules/python/complex-function/index.html), now also counts the functions over 10 in the package source, and that count is 0.

## Set it up

Install house-rules 0.3.0 with its `serena` extra, `house-rules[serena]`. Then run `house-rules serena init` once per repository and commit the files it writes. Serena itself is installed once per person:

```
uv tool install -p 3.13 serena-agent
serena init
claude mcp add --scope user serena -- serena start-mcp-server --context claude-code --project-from-cwd
```

Then, in a repository that has the shared files, run this once per checkout and restart the agent:

```
house-rules serena setup
```

Serena can change files and run commands, and its documentation says that only a sandbox fully contains it. Use it on code you trust.

## What we have not shown

- **Speed.** We have no timing that shows Serena is faster than grep. We can show correct callers and unchanged output.
- **Other language servers.** We compared several by running them directly. Inside Serena we have used only pyright.
- **The paid option.** Serena can use a JetBrains editor through a paid plugin, which promises more kinds of refactoring. We have not tested it.

{% call sources() %}
`house-rules/src/house_rules/docs/serena/`, `house-rules/src/house_rules/docs/refactor/`, `house-rules/src/house_rules/serena/guard.py`, `house-rules/src/house_rules/hooks.py`, `.claude/settings.json`, `house-rules.toml` (at the tag `house-rules-v0.3.0`); the three newest `refactor` commands from `main` at commit `352b6cd`
`docs/project/serena/plan.md`, for the first full run; `pyproject.toml` for the complexity limit
The guard, the edit hook, `serena check`, `refactor uses` and `refactor tree` were run for this page on December 27, 2026
Serena: [README](https://github.com/oraios/serena), [client setup](https://oraios.github.io/serena/02-usage/030_clients.html), [configuration](https://oraios.github.io/serena/02-usage/050_configuration.html) and [security](https://oraios.github.io/serena/02-usage/070_security.html)
{% endcall %}
