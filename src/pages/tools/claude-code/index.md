---
title: Claude Code: hooks, skills and agents
description: How Claude Code fits into the lifecycle: the hooks that run house rules after each edit and at the end of a turn, the skills that carry judgment, and the commands for review and parallel work.
---

# Claude Code: hooks, skills and agents

Claude Code is the coding agent that makes most of the edits in our repositories. Its hooks run our checks inside the agent's own loop, its skills carry the steps that need judgment, and a person still reviews and commits the result.

{% call status() %}
{{ tag("runs") }} The hooks, skills, commands and agents on this page are checked into miri-py under `.claude/`. {{ tag("proposal") }} marks the parts that are not built.
{% endcall %}

## Why the agent needs hooks

A skill or a line in `CLAUDE.md` tells the agent what to do, and the agent may still skip it. A hook, by contrast, runs every time. An agent hears about a problem from a hook while it still holds the context to fix it, and the commit hook and CI repeat the same check later for anyone who skipped the hook. In this lifecycle a hook is the fast copy of a gate, and CI is the copy nobody can skip.

None of that is special to Claude Code. The [lifecycle page](../../lifecycle/index.html) lists what any coding agent needs in order to run the same hooks. This page covers the setup we use.

## The agent's loop { #the-agents-loop }

{% call figure(244,
     title="The agent's loop with two hooks",
     desc="The agent edits a file. The edit hook compares the file with HEAD; if a rule's count rose it returns exit 2 and the agent fixes the edit, looping back. When the agent ends its turn, the Stop hook runs house-rules check and the type gates; on a first failure the turn continues and the agent fixes it. When the turn ends clean, a person reviews the change and runs the commit, and the commit hook and CI repeat the checks. Skills and commands help at three stations: pydantic and testing at the edit, falsify when the turn ends, and the reviewpr commands at the review.",
     caption="Hooks and skills in one turn; the skills are in blue italics. The two hooks send the agent back to fix its own work. A second Stop failure in a row lets the turn end, so an unfixable failure cannot hold the session.") %}
<rect class="map-zone" x="584" y="0" width="152" height="244"/>
{{ note(10, 22, "The agent's turn", "area") }}
{{ note(724, 22, "A person", "area end") }}
{{ line("rules", "M80 150H660") }}
{{ loop("M506 150V74l-10 -10H76l-10 10V122", agent=true) }}
{{ note(330, 50, "first failure: keep going") }}
{{ loop("M222 150V114l-10 -10H104l-10 10V122", agent=true) }}
{{ note(158, 133, "count rose: fix") }}
{{ stop(80, 150, width=48) }}
{{ stop(222, 150) }}
{{ stop(364, 150) }}
{{ stop(506, 150) }}
{{ stop(660, 150) }}
{{ label(80, 184, "Edit", "a file changes", skills="pydantic, testing") }}
{{ label(222, 184, "Edit hook", "file against HEAD") }}
{{ label(364, 184, "Turn ends", "the agent stops", skills="/falsify") }}
{{ label(506, 184, "Stop hook", "rules + type gates") }}
{{ label(660, 184, "Review, commit", "hook and CI repeat", skills="/reviewpr-*") }}
{% endcall %}

### The edit hook

After every `Edit`, `Write` or `MultiEdit` call, and after an edit through [Serena](../../mcp/serena/index.html), Claude Code runs `poetry run house-rules hook edit` with a 30-second limit. That hook compares the edited file with its own copy at `HEAD`. When a rule's count in that file rose, it exits 2, and Claude Code shows the message to the model. Comparing with `HEAD` matters, because an agent told about every old finding in a file would start fixing unrelated code.

### The Stop hook

When the agent ends a turn, Claude Code runs `poetry run house-rules hook stop` with a 120-second limit. If a file under the configured paths changed, the hook runs `house-rules check`, then basedpyright and the isinstance audit from the `stop-also` list. Any failure among those keeps the turn going once.

### When a hook cannot judge

Both hooks exit 0 on anything they cannot judge, such as input that is not the hook's JSON or a git command that fails. A hook that blocked on its own errors would stop work for no reason. The same rule appears in miri's plugin, whose README is titled "Silence is the product": a binding prints only when it has a finding.

### What the hooks do not cover

Only Claude Code runs these hooks, so an edit made in another editor or by hand skips them; the commit hook and CI catch it later. {{ tag("proposal") }} The release proposal also notes that a dispatched subagent fires `SubagentStop` instead of `Stop`. miri-py wires only `Stop`, and a `SubagentStop` entry running the same command would close that gap.

## Instructions and skills

`CLAUDE.md` at the root of the repository is loaded in every session. Its section "Code conventions that are actually enforced here" lists the patterns on the [patterns page](../house-rules/patterns/index.html), and it points to the skills for anything that needs judgment.

A skill is a folder of instructions the agent loads when a task fits it. miri-py ships thirteen skills under `.claude/skills/`. Some of them carry engineering standards (`engineering-standards`, `pydantic`, `python-enums`, `testing`, `oo-design`). Others carry a workflow: `prose-check` runs arghos on any page an agent edits, and `parallel-agents` runs several agents at once. The [skills page](../../skills/index.html) lists them all, with where each came from. A skill never replaces a check: the prose skill, for example, is a convention until a hook or CI runs arghos.

## Commands and agents for review

- **[`/falsify`](../../skills/falsify/index.html)** asks a fresh agent to disprove a claim. The author of a claim is never the one to attack it, because an author fills gaps with what they meant instead of what the document says.
- **`/reviewpr-*`** commands review a pull request with one focus each: architecture, security, testing, a mentoring review or a fast pass.
- **Two agent definitions** in `.claude/agents/`: `code-reviewer` reviews working changes against the project's standards, and `fixit-expert` diagnoses a pasted failure and stays inside the files it names.

## Several agents at once

The `parallel-agents` skill runs several agents while the owner is away. Each agent works in its own git worktree cut from one commit, builds its own virtual environment and writes nothing to git. Their work comes back into the main checkout one piece at a time, smallest first, and each piece only after the owner has committed the one before. Two tasks that must change the same lines are merged into one agent.

## Plugins

miri ships a Claude Code plugin with two MCP servers, two skills and four event bindings. `miri-context` serves the metadata of installed packages to the agent, and `miri-producer` scores the project's wheel and plans each fix. Each write waits for a confirm token that the matching plan returns. A person therefore approves the plan before anything changes. arghos and wayfinder ship Claude Code plugins of their own. The [MCP servers page](../../mcp/index.html) lists every server we use.

{% call sources() %}
`.claude/settings.json`, `house-rules.toml`, `house-rules/src/house_rules/docs/claude-code-hooks.md`
`CLAUDE.md`, `.claude/skills/` (including `parallel-agents/SKILL.md`), `.claude/commands/falsify.md`, `.claude/agents/`
`plugins/miri/README.md`, `docs/project/mcp-plan.md` (section 6)
The internal release coordination proposal, December 22, 2026 (Claude hooks, `SubagentStop`)
{% endcall %}
