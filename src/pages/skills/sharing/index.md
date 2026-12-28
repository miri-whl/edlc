---
title: Sharing skills across the team
description: A proposal for one team set of skills shared by several repositories through a Claude Code plugin marketplace, with the drift measured in copies today.
---

# Sharing skills across the team

Today each repository keeps its own copy of a skill, and the copies drift apart. This page proposes one team set that every repository draws from, beside the skills that belong to a single repository.

{% call status() %}
{{ tag("proposal") }} The team set is future work, and none of it is built. The counts of today's copies were measured on December 26, 2026.
{% endcall %}

## What copying costs us { #what-copying-costs }

Most of miri-py's skills were adapted from an older internal repository. Several files now exist in two or more repositories. We compared the copies line by line:

{% call table("Skill or command", "Copies", "How far they have drifted") %}
`/falsify` | miri-py, arghos, wayfinder | Two are identical. The arghos copy lacks the section on calibration
`/commit-cmd` | All four | Three nearly agree. The MIRI Standard copy shares 8 of miri-py's 35 lines
`/pr-message` | miri-py, wayfinder | 23 lines in common, of 119 and 75
`parallel-agents` | miri-py, arghos, wayfinder | Each pair shares about 40 lines, of 132 to 170
`prose-check` | miri-py, MIRI Standard | 101 lines in common, of 139 and 144
`rewrite-to-brief` | miri-py, MIRI Standard | 73 lines in common, of 88 and 91
{% endcall %}

Some of that difference is deliberate, because a repository has its own commands and paths. The rest may be an improvement that reached one copy and missed the others, and nothing in the files tells the two apart. The checks that became the [house rules](../../tools/house-rules/index.html) had the same problem: each script kept a second copy inside the agent hook until one package replaced them.

## Two layers: the team's and the repository's { #two-layers }

{% call figure(226,
     title="One team set, and what each repository keeps",
     desc="Three lines leave one station, the team marketplace. The core line and the prose line stop at all four repositories: miri-py, arghos, wayfinder and the MIRI Standard. The Python line stops at the first three. Under each repository is a skill it keeps for itself.",
     caption="The proposal. Each repository chooses the lines it needs and keeps its own skills beside them.") %}
{{ line("types", "M80 70H665") }}
{{ line("tests", "M80 86H665") }}
{{ line("rules", "M80 102H540") }}
{{ stop(80, 70, lines=3) }}
{{ stop(290, 70, lines=3) }}
{{ stop(415, 70, lines=3) }}
{{ stop(540, 70, lines=3) }}
{{ stop(665, 70, lines=2) }}
{{ label(80, 138, "Team marketplace", ["one repository,", "with versions"]) }}
{{ label(290, 138, "miri-py", "keeps", skills="docs-site-check") }}
{{ label(415, 138, "arghos", "keeps", skills="its own plugin") }}
{{ label(540, 138, "wayfinder", "keeps", skills="usecase-*") }}
{{ label(665, 138, "MIRI Standard", "keeps", skills="glossary") }}
{{ note(16, 30, "Shared", "area") }}
{{ key(16, 209, "types", "Core") }}{{ key(110, 209, "tests", "Prose") }}{{ key(208, 209, "rules", "Python") }}
{% endcall %}

{% call table("Set", "What goes in it") %}
Core | [`/falsify`](../falsify/index.html), `/reviewme`, `/roundtrip`, `parallel-agents`, `write-agent-prompts`, `/commit-cmd`, `/pr-message`
Python | `engineering-standards`, `pydantic`, `python-enums`, `functools-singledispatch`, `oo-design`, `testing`
Prose | `prose-check`, `rewrite-to-brief`
Kept by one repository | A skill about its own product, such as `usecase-spec`, `check-authoring` or `glossary`
{% endcall %}

A shared skill holds the method, and the repository's `CLAUDE.md` holds the facts it needs, such as the test command. A skill that names one repository's paths is not ready to share.

## How Claude Code would deliver it { #how-claude-code-does-it }

Claude Code already has the parts. A **plugin** is a package that can hold skills, commands, agents and hooks. A **marketplace** is a git repository that lists plugins, and it may be private. miri-py, arghos and wayfinder each publish one today for their own tool. The team set would be one more, with a plugin for each line in the figure.

A repository then names the marketplace and its plugins in `.claude/settings.json`:

```
{
  "extraKnownMarketplaces": {
    "team": {
      "source": { "source": "github", "repo": "your-org/team-skills" }
    }
  },
  "enabledPlugins": {
    "core@team": true,
    "python@team": true
  }
}
```

The documentation names four limits to plan for:

- These settings do not install anything. Each person trusts the folder and installs each plugin once.
- A plugin's skill carries the plugin's name, so `/falsify` becomes `/core:falsify`.
- Claude Code reads a private marketplace with the person's own git credentials.
- When a plugin sets a `version`, people stay on their copy until that number changes. Every release has to raise it.

## For a whole organization

Two more routes reach everyone without a change in each repository:

- **Managed settings.** An administrator can turn on plugins for everyone and limit which marketplaces people may add. A skill can also be placed in the managed settings folder, where it wins over a personal or project skill of the same name.
- **The organization's plugin list in claude.ai.** On a Team or Enterprise plan, an owner can offer a plugin, install it by default or require it. It reaches Claude Code for members who sign in with their claude.ai account.

We would start with the marketplace, because each repository can then choose its sets and a pull request shows the choice. The organization routes suit the few skills that everybody should have.

## The steps

1. Create the team repository with one plugin, core, and one skill, `/falsify`. Its copies differ least.
2. Turn it on in wayfinder and arghos, and delete their copies in the same pull request.
3. Merge each remaining skill's copies into one, and move repository facts into `CLAUDE.md`.
4. Record a [source block](../index.html#citing-a-public-skill) in each skill that came from somewhere else.
5. Add a check to CI that fails when a repository holds a copy of a team skill.

## Still to decide

- **Public or private.** miri-py and the MIRI Standard are public. An outside contributor could not load skills from a private marketplace.
- **Who approves a change.** A change to a team skill changes how agents work in every repository.
- **Hooks.** A plugin can carry hooks as well, so the core set could bring the house-rules hooks to wayfinder, which has none today.

{% call sources() %}
The copies, compared at miri-py `ea1e019`, MIRI Standard `7cd5654`, arghos `1ad7707` and wayfinder `1789a35`; each marketplace is `.claude-plugin/marketplace.json`
Claude Code documentation: [skills](https://code.claude.com/docs/en/skills), [plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces), [hosting a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace), [plugins for an organization](https://code.claude.com/docs/en/plugins/org) and [settings](https://code.claude.com/docs/en/settings), read on December 26, 2026
Claude documentation: [managing plugins for an organization](https://claude.com/docs/plugins/admin)
{% endcall %}
