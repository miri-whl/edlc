---
title: /falsify: try to prove a claim wrong
description: How the falsify command works: a fresh agent restates a claim so it could be false, tries to break it with a control, and reports what it ran.
---

# `/falsify`: try to prove a claim wrong

Give `/falsify` one claim, and an agent that had no part in it tries to break it. The agent then reports what it ran and whether the claim held.

{% call status() %}
{{ tag("runs") }} The command is checked into miri-py, arghos and wayfinder. {{ tag("convention") }} No hook starts it: a person or an agent has to ask.
{% endcall %}

## Why we attack claims

An agent asked to check a claim looks for evidence that supports it, and some can always be found. Two of our agents once agreed that a guard worked, and a single bad input showed that it did not. The word *falsify* changes the task. The agent must first name what would make the claim false, and then go and look for that.

The idea is Karl Popper's: a claim that no test could refute has not said anything a test can check.

## The loop

{% call figure(196,
     title="The five steps of a falsify pass",
     desc="Five stations from left to right: restate the claim so it could be false, find the artifact it is about, pick a technique, run it with a control, and report. A loop leads from the report back to the first station: a refuted claim is corrected, and the corrected claim can be attacked again.",
     caption="One pass. A claim that holds goes out with a list of what was not tested.") %}
{{ line("types", "M80 110H660") }}
{{ loop("M660 110V58l-10 -10H90l-10 10V82", agent=true) }}
{{ note(370, 34, "refuted: correct the claim, then attack the new one") }}
{{ stop(80, 110) }}
{{ stop(225, 110) }}
{{ stop(370, 110) }}
{{ stop(515, 110) }}
{{ stop(660, 110) }}
{{ label(80, 148, "1. Restate", ["so it could", "be false"]) }}
{{ label(225, 148, "2. Find", ["the thing the", "claim is about"]) }}
{{ label(370, 148, "3. Pick", ["a technique", "that fits it"]) }}
{{ label(515, 148, "4. Run", ["with a control", "beside it"]) }}
{{ label(660, 148, "5. Report", ["the command", "and its output"]) }}
{% endcall %}

## Who runs it

The author of a claim never attacks it, because an author reads what they meant into what the page says. The rule also covers an agent that has argued for the claim in the same session. Such an agent starts a new one and gives it three things: this command, the document and the claim. It leaves out its own reasons, since those would lead the new agent to the same answer.

The new agent edits nothing. Its verdict is passed on as written, and anyone who disagrees says so separately.

## The five steps

### 1. Restate the claim so it could be false

"The config is fragile" cannot be tested. "A typo in this section is silently accepted" can. Some claims turn out to be decisions, such as "should we delete the cache?". The agent then names the person who owns the decision and stops.

One sentence often holds two claims, a fact and a conclusion drawn from it. The agent splits them, because the fact can be true while the conclusion is false.

### 2. Find the thing the claim is about

A claim about a test is settled by running that test on chosen inputs. A claim about a tool's output is settled by running the tool. The agent goes to that thing itself and ignores whatever file happens to be open.

### 3. Pick a technique that fits

{% call table("The claim is about", "What the agent does") %}
What a test or guard accepts | Feeds it a case that must fail. A pass means the guard is weaker than its name
What a tool reports | Runs it and reads the real output and exit code
Something that "can happen" | Tries to make it happen from real inputs
A file and line, or a quotation | Opens the file
A count or a ratio | Counts again by another method
How the program behaves | Probes the object the program really builds
A decision | Names the owner and stops
{% endcall %}

### 4. Run it with a control

A probe that shows only the expected effect may have shown a coincidence. The agent therefore also shows a case where the effect should be absent, and is. It keeps every command and its real output.

### 5. Report

{% call table("Verdict", "What the report must say") %}
Refuted | The command and output that broke the claim, and the correct statement
Confirmed | Each way the agent tried to break it, and what it did not test
Partially correct | Which part holds and which part fails, kept apart
{% endcall %}

The report also names any condition the agent had to invent. A failure that appears only under invented conditions is a different failure from the one that was claimed.

## What it has found

A pass on our release proposal refuted two of its eleven claim groups and found six more only partly correct. The [lesson on agreement](../../lessons/trusting-results/index.html#agreement-between-agents-is-no-evidence) says what we took from it. In arghos, version 0.2.8 fixed the defects a pass had found in a real report.

## When to use it

- Before a plan or a design is built on a claim nobody has tested.
- After an agent reports that something is fixed, impossible or already covered.
- When two agents agree and neither of them opened the file.

Skip it when a test can hold the claim for good. A [guardrail](../../guardrails/index.html) repeats its check on every change, and a falsify pass checks once.

## Read the command

The full text is in miri-py: [`falsify.md`](https://github.com/miri-whl/miri-py/blob/main/.claude/commands/falsify.md). To use it in another repository, copy the file into `.claude/commands/` and type `/falsify` followed by the claim. Its examples come from another of our repositories, so the names in them will not exist in yours.

{% call sources() %}
`.claude/commands/falsify.md` (at commit `ea1e019`)
arghos: `.claude/commands/falsify.md`, commit `38fce5f`; wayfinder: `.claude/commands/falsify.md`
Karl Popper, <cite>The Logic of Scientific Discovery</cite>
The falsify pass on the internal release coordination proposal
{% endcall %}
