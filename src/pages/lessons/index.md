---
title: Lessons from auditing our checks
description: What audits of our quality checks taught us, one theme to a page: keeping one copy of a check, making sure it runs, writing rules that hold, keeping ratchets honest, naming returned values, trusting results, and finding copied code.
---

# Lessons from auditing our checks

In December 2026 we audited every quality check in four other repositories, and earlier in the year we kept a record of what went wrong in miri-py's own gates. The same few failures came up again and again. These pages state them as general lessons, one theme to a page.

{% call status() %}
**Where these come from.** The cross-repository audit was done by four read-only agents, one per repository, which read every hook, make target, CI step and baseline file without running anything. Its counts come from reading files. The miri-py examples come from the comments its own config files keep next to each gate. Both audits are internal. These pages carry over their lessons and leave out the names.
{% endcall %}

## [Keep one copy of each check](one-check/index.html) { #one-check }

- [One tool, scored several ways](one-check/index.html#one-tool-scored-several-ways)
- [Copies drift](one-check/index.html#copies-drift)
- [The same tool, configured differently, gives numbers nobody can compare](one-check/index.html#the-same-tool-configured-differently-gives-numbers-nobody-can-compare)

## [Make sure the check runs](checks-that-run/index.html) { #checks-that-run }

- [A check that runs only as a commit hook can be skipped](checks-that-run/index.html#a-check-that-runs-only-as-a-commit-hook-can-be-skipped)
- [Gates miss code they were meant to cover](checks-that-run/index.html#gates-miss-code-they-were-meant-to-cover)
- [A rule nobody checks is a wish](checks-that-run/index.html#a-rule-nobody-checks-is-a-wish)
- [A hook gives way, and CI does not](checks-that-run/index.html#a-hook-gives-way-and-ci-does-not)
- [The release gate cannot be a subset of CI](checks-that-run/index.html#the-release-gate-cannot-be-a-subset-of-ci)

## [Write a rule that holds](writing-rules/index.html) { #writing-rules }

- [A finding seen twice becomes a check](writing-rules/index.html#a-finding-seen-twice-becomes-a-check)
- [Compare a new rule with the checker it replaces](writing-rules/index.html#compare-a-new-rule-with-the-checker-it-replaces)
- [Fix a false alarm in the rule](writing-rules/index.html#fix-a-false-alarm-in-the-rule)

## [Keep a ratchet honest](ratchets/index.html) {{ new("2026-12-30") }} { #ratchets }

- [Count the code the baseline covers](ratchets/index.html#count-the-code-the-baseline-covers)
- [A number that goes up is not a ratchet](ratchets/index.html#a-number-that-goes-up-is-not-a-ratchet)
- [Say who may raise the number](ratchets/index.html#say-who-may-raise-the-number)
- [Leave no slack in a new ratchet](ratchets/index.html#leave-no-slack-in-a-new-ratchet)
- [Fix the settings along with the number](ratchets/index.html#fix-the-settings-along-with-the-number)

## [Name the values you return](named-values/index.html) {{ new("2026-12-30") }} { #named-values }

- [A swap the type checker accepts](named-values/index.html#a-swap-the-type-checker-accepts)
- [Use a class with named fields](named-values/index.html#use-a-class-with-named-fields)
- [Take on the rule without stopping work](named-values/index.html#take-on-the-rule-without-stopping-work)

## [Check the result before you trust it](trusting-results/index.html) { #trusting-results }

- [Compute numbers; never type them](trusting-results/index.html#compute-numbers-never-type-them)
- [Agreement between agents is no evidence](trusting-results/index.html#agreement-between-agents-is-no-evidence)
- [Ask a tool something you already know](trusting-results/index.html#ask-a-tool-something-you-already-know)
- [Two errors also match](trusting-results/index.html#two-errors-also-match)

## [Commonality](commonality/index.html) { #commonality }

How to find code that was copied and renamed, decide what to merge, and keep the public API as it is.

- [Adopt the detector, own the judgment](commonality/index.html#find-use-a-tool-that-ignores-names)
- [Testing eight clone detectors](commonality/detector-test/index.html), with the copies and a script to run
- [Merge without changing the public shape](commonality/index.html#merge-keep-the-public-shape)

## Further reading

Lilian Weng's [Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/) (July 2026) describes a harness as "the system surrounding a base model" that runs its tools, manages its context and evaluates results. Two of the article's patterns match what we do. The first pattern keeps durable state in files instead of in the agent's context. The second runs subagents in parallel and stores their outputs as files and status records so that the parent can recover after an interruption. The guardrails on this site make the evaluation part of that harness deterministic.

{% call sources() %}
Each page lists its own sources
Lilian Weng, [Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/), Lil'Log, July 4, 2026
{% endcall %}
