---
title: Check the result before you trust it
description: Lessons on results that looked right and were not: numbers typed by hand, agents that agreed, a tool that found nothing, and two errors that matched.
---

# Check the result before you trust it

A result can look right and still be wrong. These lessons are about testing the answer before you act on it.

## Compute numbers; never type them

Any number a person or an agent has to remember to update goes stale. In one audited repository, a plan's progress percentage, typed by hand, still read 39 per cent weeks later. In miri-py's CI, a printed line kept stating old dogfood scores for several commits after the pins moved, because a print cannot fail. The line now prints from the pinned values themselves.

## Agreement between agents is no evidence

Two agents that agree prove nothing on their own. An agent's objection should cite a file and a line in the objector's own repository. We use a [`/falsify`](../../skills/falsify/index.html) command for claims that matter: a fresh agent tries to disprove the claim, and the agent that wrote the claim is never the one to attack it. A falsify pass on the release proposal refuted two of its eleven claim groups and found six more only partly correct.

## Ask a tool something you already know

Serena, the server we use to find code by symbol, leaves callers out when its language server cannot resolve the installed packages. It reports no error, so a wrong answer looks the same as "nothing calls this".

**The lesson:** before trusting a tool's "nothing found", ask it for something you know is there. miri-py's [Serena setup](../../mcp/serena/index.html#prove-it-first) does this, and turns its hooks on only after the right answer.

## Two errors also match

We built 144 documents before and after a refactor and compared them byte for byte. The first run matched, because both versions had failed with the same error.

**The lesson:** check that the recorded runs succeeded before you trust a match. Then break something on purpose and see the comparison fail. In the next refactor, one broken marker changed 726 of 1,514 outputs.

{% call sources() %}
An internal audit of checks across four repositories, dated December 22, 2026
An internal release coordination proposal, dated December 22, 2026
miri-py: `.github/workflows/ci.yml`, `.claude/commands/falsify.md`
miri-py: `docs/project/serena/plan.md`, on a branch, December 27, 2026
{% endcall %}
