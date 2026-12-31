---
title: MCP servers: the tools an agent can call
description: The MCP servers our coding agents use, what each one serves, how often it is called, where each fits in the loop, and what to ask before adding one.
---

# MCP servers: the tools an agent can call

An MCP server is a program that offers tools to a coding agent over the Model Context Protocol. We use servers to open a browser, read a package's metadata and check prose. In miri-py we also use Serena, which finds and edits code by symbol.

{% call status() %}
{{ tag("runs") }} Our own servers and Playwright, as counted on December 27, 2026. Serena runs in miri-py, and its setup is part of house-rules 0.3.0.
{% endcall %}

## Where a server fits

{% call table("Part", "What it gives the agent", "Who decides that it runs") %}
[Hook](../tools/claude-code/index.html) | A check on what it just did | The coding tool, every time
[Skill](../skills/index.html) | Instructions for a kind of work | The agent, or a person who types its name
MCP server | Tools it can call, with typed arguments and answers | The agent, within the permissions a person set
{% endcall %}

A server adds an ability and enforces nothing. A result that must hold still needs a hook or a CI gate behind it.

## The servers we use

{% call table("Server", "What it is for", "Tools", "How it is connected", "Calls") %}
[Playwright](https://github.com/microsoft/playwright-mcp) (public) | Opens a page in a real browser, clicks through it and takes screenshots | not counted | One developer's own settings | 382
[arghos](../tools/arghos/index.html) (ours) | Checks prose, and runs paid reviews after a person approves the cost | 24 | The arghos plugin | 13
[`miri-context`](../tools/miri/index.html) (ours) | Serves the metadata that installed packages ship | 8 | The miri plugin | 8
[`miri-producer`](../tools/miri/index.html) (ours) | Scores a project's wheel, then plans and runs each fix | 21 | The miri plugin | 3
[wayfinder](../tools/wayfinder/index.html) (ours) | Runs findability studies on a web app | 26 | The wayfinder plugin | 0
{% endcall %}

The last column counts calls in the Claude Code session logs still on one machine, from September 19 to December 27, 2026. It covers miri-py, the MIRI Standard, arghos, wayfinder and this site. Another developer's numbers would differ. We started with Serena at the end of that period, so it is not in the table.

We build four servers and rarely call them in our own work. Playwright takes most of the calls, yet no repository declares it. A new developer has to learn about it from a colleague.

Our servers put a person in front of the costly steps. A tool that writes a wheel or spends money needs a token from its matching plan tool, and the agent shows the plan before it asks for a yes. The [patterns page](../tools/house-rules/patterns/index.html#one-service-path-for-the-cli-and-the-mcp-server) explains how each server shares one code path with its command line.

## Servers in the loop

{% call table("Step", "Server", "What the agent asks it") %}
Read the code | [Serena](serena/index.html) | Where is this symbol defined, and who uses it?
Use a dependency | `miri-context` | Does this function exist, and is it deprecated?
Write the change | [Serena](serena/index.html) | Rename this method everywhere it is used
Check a page | Playwright, arghos | Does it fit a phone screen? Does it read well?
Prepare a release | `miri-producer` | What does the wheel score, and what should we fix first?
{% endcall %}

## Serena, for code { #serena }

Serena finds, edits and renames Python by symbol. It is the first server we use that changes our source files, so it needed more than an install:

- **A proof.** Serena can miss callers without reporting an error. Our setup asks it for a caller we already know before it turns anything on.
- **A guard.** A hook refuses a built-in edit of existing Python and names the Serena call to use.
- **A wider edit hook.** The edit hook in house-rules 0.2.0 did not see a Serena edit. The one in 0.3.0 does, once the settings name Serena's tool.

The [Serena page](serena/index.html) covers the setup, what Serena cannot see, the refactoring cycle and the first full run.

## Before we add a server { #adding-a-server }

{{ tag("proposal") }} A server runs with the developer's own access, and its tool descriptions become text the agent reads. Answer these questions in the pull request that adds one:

- Who publishes it, under which licence, and which version do we use?
- What can it write, run or send away from the machine?
- Do our hooks see the changes it makes?
- Is it for everyone on the repository, or for one person's settings?
- What would make us remove it?

{% call sources() %}
miri-py: `.claude/settings.json`, `plugins/miri/.mcp.json` (at commit `ea1e019`); the Serena setup is at the tag `house-rules-v0.3.0`
arghos: `.claude/settings.json`, `plugin/.mcp.json` (at commit `1ad7707`); wayfinder: `plugin/.mcp.json` (at commit `1789a35`)
Tool counts: each server's own `tools/list` answer, from the copies installed on December 27, 2026
Claude Code: [MCP servers](https://code.claude.com/docs/en/mcp) and [hooks](https://code.claude.com/docs/en/hooks)
{% endcall %}
