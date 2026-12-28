---
title: Skills: the steps that need judgment
description: The skills and commands our coding agents use, how they pair with hooks, and where each one came from. Covers miri-py, the MIRI Standard, arghos and wayfinder.
---

# Skills: the steps that need judgment

A skill is a file of instructions that a coding agent loads when a task fits it. We use skills for the work no script can judge, such as shaping a design or attacking a claim, and we back them with hooks wherever a script can check the result.

{% call status() %}
{{ tag("runs") }} Every skill and command on this page is checked into one of our repositories, as counted on December 26, 2026. {{ tag("convention") }} applies to all of them in one sense: the agent may skip a skill.
{% endcall %}

## Skills and hooks work as a pair { #skills-and-hooks }

{% call figure(290,
     title="Skills and hooks along one change",
     desc="Four stations from left to right: plan, write, the end of a turn, and review and commit. The skills line stops at all four, with falsify on the plan, pydantic and testing while writing, falsify on the agent's report at the end of a turn, and prose-check and the reviewpr commands at the review. The hooks line starts at writing and stops at the last three: the edit hook, the Stop hook and the commit hook. Three loops lead back: a refuted plan is corrected, a failed hook sends the agent back to writing, and a fault found in review does the same.",
     caption="One change with its skills and its hooks. A skill helps the agent do the step well, and a hook checks the result.") %}
{{ line("types", "M102 130H650") }}
{{ line("rules", "M280 146H650") }}
{{ loop("M90 130V154l-10 10H38l-10 -10V140l10 -10H61", agent=true) }}
{{ loop("M470 130V96l-10 -10H302l-10 10V102", agent=true) }}
{{ loop("M650 130V58l-10 -10H278l-10 10V102") }}
{{ note(102, 104, "refuted: correct it") }}
{{ note(381, 110, "a hook fails: fix it") }}
{{ note(460, 34, "a review finds a fault: fix it") }}
{{ stop(102, 130, width=48) }}
{{ stop(280, 130, lines=2, width=48) }}
{{ stop(470, 130, lines=2) }}
{{ stop(650, 130, lines=2) }}
{{ label(102, 190, "Plan", "no hook", skills="/falsify") }}
{{ label(280, 190, "Write", "edit hook", skills="pydantic, testing") }}
{{ label(470, 190, "Turn ends", "Stop hook", skills="/falsify") }}
{{ label(650, 190, "Review, commit", "commit hook", skills=["/reviewpr-*", "prose-check"]) }}
{{ key(16, 273, "types", "Skills and commands: the agent may skip them") }}{{ key(365, 273, "rules", "Hooks: run without being asked") }}
{% endcall %}

A hook runs every time and can only repeat a check that a script can make. A skill can ask for judgment, and the agent decides whether to load it. Each covers what the other lacks, so a step that matters gets both when it can.

{% call table("Step", "Skill or command", "What checks it") %}
Write Python | [`pydantic`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/pydantic/SKILL.md), [`python-enums`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/python-enums/SKILL.md), [`engineering-standards`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/engineering-standards/SKILL.md) | The [house rules](../tools/house-rules/python/index.html), from the edit hook to CI
Write a test | [`testing`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/testing/SKILL.md) | pytest and the coverage floor in CI
Write a page | [`prose-check`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/prose-check/SKILL.md) | arghos, run by hand. No hook runs it
Settle a claim | [`/falsify`](falsify/index.html) | Nothing automatic. The report must show each command and its output
Commit | `/commit-cmd` | The commit hook, then CI
{% endcall %}

The newest pair is for refactoring, on a branch in miri-py. The `serena-refactor` skill explains when to use Serena, and a guard hook refuses an edit that goes around it. We added the hook because the skill alone was not enough. The [Serena page](../mcp/serena/index.html) tells that story.

The [lifecycle page](../lifecycle/index.html) shows the same steps with every gate, and the [Claude Code page](../tools/claude-code/index.html) explains how the hooks are wired.

## What the four repositories hold { #what-the-repositories-hold }

{% call table("Repository", "Skills", "In its plugin", "Commands", "Agents", "house-rules hooks") %}
miri-py | 12 | 2 | 22 | 2 | yes
MIRI Standard | 7 | 0 | 1 | 0 | no
arghos | 1 | 2 | 2 | 0 | yes
wayfinder | 6 | 2 | 7 | 2 | no
{% endcall %}

wayfinder runs the house rules without the agent hooks, so its agent hears about a finding later than it could. The MIRI Standard holds specifications and no Python package. Its settings make the agent ask before each commit and push.

Claude Code starts a command in the same way as a skill, with a slash and its name. A command is one file under `.claude/commands/`. A skill is a folder, so it can carry reference files beside its instructions.

## Skills that check a claim

- **[`/falsify`](falsify/index.html)** sends a fresh agent to disprove one claim. miri-py, arghos and wayfinder each have it, in nearly the same words. It has [a page of its own](falsify/index.html).
- **`/reviewme`** (wayfinder) attacks the code on a branch and edits nothing. A finding needs the command and the output that show it.
- **`/reviewpr-*`** (miri-py) is six reviews of a pull request, one focus each: standard, fast, architecture, security, testing and mentoring.

## Skills that run several agents

- **[`parallel-agents`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/parallel-agents/SKILL.md)** (miri-py, arghos, wayfinder) runs several agents while the owner is away. Each has its own git worktree and writes nothing to git. The owner reviews their work one piece at a time.
- **`/roundtrip`** (wayfinder) gives a plan to one agent that writes the code and another that attacks it. The coordinator writes no code, and the loop stops after two coding rounds unless the owner allows more.
- **`write-agent-prompts`** (wayfinder) splits a plan into prompts, one for each agent. It first checks that the plan is ready to split.

## Skills that carry a code standard { #skills-that-carry-a-standard }

{% call table("Skill", "What it teaches") %}
[`engineering-standards`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/engineering-standards/SKILL.md) | An index of 22 short standards. The agent reads only the ones its task needs
[`pydantic`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/pydantic/SKILL.md) | Trust the types a model guarantees, and use None only when it says something
[`python-enums`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/python-enums/SKILL.md) | Keep a fixed set of values, with its data and its questions, in an enum
[`functools-singledispatch`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/functools-singledispatch/SKILL.md) | Replace a chain of `isinstance` tests with one function per type
[`oo-design`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/oo-design/SKILL.md) | Find a class that does too much and split it
[`architecture`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/architecture/SKILL.md) | Plan module boundaries and measure a design change
[`testing`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/testing/SKILL.md) | How tests are laid out, marked and run
{% endcall %}

All seven are in miri-py. Some of what they teach has since become a check. The enum skill, for example, now has three [house rules](../tools/house-rules/python/index.html) behind it.

## Skills for prose and sites

{% call table("Skill", "Where", "What it does") %}
[`prose-check`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/prose-check/SKILL.md) | miri-py, MIRI Standard | Runs arghos on a page and explains what each number means
[`rewrite-to-brief`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/rewrite-to-brief/SKILL.md) | miri-py, MIRI Standard | Rewrites a long piece round by round against a written brief
[`docs-site-check`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/docs-site-check/SKILL.md) | miri-py | Audits the whole documentation site before anyone edits it
[`site-check`](https://github.com/miri-whl/miri-standard/blob/main/.claude/skills/site-check/SKILL.md) | MIRI Standard | Does the same for a generated site, and fixes the sources
[`docs`](https://github.com/miri-whl/miri-py/blob/main/.claude/skills/docs/SKILL.md), [`docs`](https://github.com/miri-whl/miri-standard/blob/main/.claude/skills/docs/SKILL.md) | miri-py, MIRI Standard | Two skills with one name: each holds its own repository's documentation style
{% endcall %}

## Skills for one product

- **MIRI Standard:** [`check-authoring`](https://github.com/miri-whl/miri-standard/blob/main/.claude/skills/check-authoring/SKILL.md) for the check files, [`schema-governance`](https://github.com/miri-whl/miri-standard/blob/main/.claude/skills/schema-governance/SKILL.md) for the schemas and their weights, and [`glossary`](https://github.com/miri-whl/miri-standard/blob/main/.claude/skills/glossary/SKILL.md) for its terms.
- **wayfinder:** `usecase-spec`, `usecase-explore` and `usecase-heal` write a goal, find its path and repair a broken one. `commit-style` holds its commit messages to one form.
- **Shipped to users in a plugin:** [`miri-wheels`](https://github.com/miri-whl/miri-py/blob/main/plugins/miri/skills/miri-wheels/SKILL.md) and [`miri-producer`](https://github.com/miri-whl/miri-py/blob/main/plugins/miri/skills/miri-producer/SKILL.md), `arghos-cli` and `arghos-mcp`, `wayfinder-cli` and `wayfinder-mcp`.

## Where the skills came from

We searched every skill, command and agent file in the four repositories for a named source, and looked at the commit that added each one.

{% call table("Origin", "Which ones") %}
Written for the repository | The prose, site, glossary, schema, use-case and plugin skills. No outside source is recorded
Adapted from one of our internal repositories | The seven code-standard skills, miri-py's `docs` skill, and its commands and agents apart from `/falsify`, brought in on August 18, 2026 with examples rewritten for wheels. arghos and wayfinder adapted `parallel-agents` the same way
Cites a public article | `python-enums` and `functools-singledispatch`, listed below
Taken from a public skill | None is recorded
No origin recorded | `/falsify`, wayfinder's commands and agents, including `/roundtrip` and `/reviewme`, and its `write-agent-prompts` and `commit-style` skills
{% endcall %}

These are the public sources the two skills cite:

- `python-enums`: [The Enum Trick Every Python Developer Needs to Master](https://medium.com/the-pythonworld/the-enum-trick-every-python-developer-needs-to-master-4b39cb6ad92c) on Medium, [Real Python's enum guide](https://realpython.com/python-enum/) and the [Python enum documentation](https://docs.python.org/3/library/enum.html).
- `functools-singledispatch`: [an article on functools](https://blog.stackademic.com/pythons-functools-library-the-hidden-gem-for-advanced-programming-a4622a3f81b8) on Stackademic and the [Python functools documentation](https://docs.python.org/3/library/functools.html#functools.singledispatch).

We also searched public code on GitHub for a distinctive sentence from eight of the older files, `/falsify` among them, and found no copy. That search covers only what GitHub indexes, and it did not find our own public copies either. It cannot prove that a file is original.

## Sharing skills across the team { #sharing-skills }

{{ tag("proposal") }} Six of these skills and commands exist as copies in two or more repositories, and most of the copies have drifted apart. The page on [sharing skills](sharing/index.html) proposes one team set, delivered as a Claude Code plugin, beside the skills each repository keeps for itself.

## Citing a public skill

{{ tag("proposal") }} A skill taken from the web should say so in the file itself, because the commit that brought it in is hard to find later. Four lines at the end of `SKILL.md` are enough:

```
## Source

- From: <link to the skill, at the commit it was copied from>
- Author and licence: <name>, <licence>
- Changed here: <what we rewrote, or "nothing">
```

Read a public skill in full before adding it. Its text becomes instructions to an agent that can run commands on your machine.

{% call sources() %}
`.claude/skills/`, `.claude/commands/`, `.claude/agents/`, `.claude/settings.json`, `plugins/miri/skills/` (at commit `ea1e019`); the import is commit `d0034a1`
MIRI Standard: `.claude/` (at commit `7cd5654`)
arghos: `.claude/`, `plugin/skills/` (at commit `1ad7707`)
wayfinder: `.claude/`, `plugin/skills/` (at commit `1789a35`)
GitHub code search, run on December 26, 2026
{% endcall %}
