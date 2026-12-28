---
title: arghos: checking our documentation
description: How we check the prose of our documentation with arghos: the free lint and clarity checks, the thresholds, and the paid panel review used for long pieces.
---

# arghos: checking our documentation

arghos checks prose. Its free checks need no model call. They find the marks of machine-written text and the sentences a reader will misread. Its paid checks put a document in front of a panel of editorial lenses. We run the free checks on every page we write, this site included.

{% call status() %}
{{ tag("runs") }} arghos 0.10.1, on December 24, 2026. {{ tag("convention") }} In miri-py, arghos runs through the `prose-check` skill, and no commit hook or CI step runs it yet.
{% endcall %}

## Why we check prose at all

Readers stop trusting a page once it reads as machine-written, however good its content. Much of our documentation is now drafted by an agent, and no writer can grade their own work. arghos measures the patterns that give a machine away. With those measures, neither the agent nor the person reviewing has to judge by feel. Each arghos finding is a hypothesis about a defect, and the writer checks it against the text before acting on it.

## The free pass

Two commands run on every file a change touches. Both work on Markdown and on HTML:

```
arghos lint --ban-em-dash --each --allow harness <file>
arghos lint --clarity-only --json <file>
```

The first finds mechanical tells: em dashes, a list of overused words, throat-clearing openers, and constructions such as a page narrating itself. Those rules are written in the skill's `writing-rules.md`. Of the two flags, `--ban-em-dash` makes every em dash a finding, and `--allow harness` keeps a word miri-py needs for its real test harness.

The second reads each sentence on a dependency parse. It sorts findings into three tiers. The `fail` tier marks a sentence a reader will misread, such as a figure of speech or a clause used as a subject. The `read` tier asks the writer to reread a sentence. The `info` tier is counted and hidden. The same pass measures flow and cadence across the whole page.

{% call table("Measure", "Ceiling", "What it means") %}
Findings in the `fail` tier | 0 | A sentence a reader will misread
`jumps_per_100` | 25 | How often a sentence starts from nothing the one before set up
`comma_tail_rate` | 5 | Sentences that trail into an extra comma clause
`paragraph_closers` | 1 | Paragraphs that end on a summing-up line
`echo_openers` | 0 | A sentence that opens by repeating the last one's words
`clause_chain_rate` | 1 | Sentences built from three or more chained clauses
{% endcall %}

Flow means little on a short page or a reference page. Under about 15 sentence pairs the skill says to ignore `jumps_per_100`, and a page made mostly of tables will always score high there.

## How a page gets fixed

{% call figure(246,
     title="From a draft to a checked page",
     desc="A draft goes through the free pass: arghos lint, then the clarity check. Findings are fixed from the top down: structure first, then paragraphs, then sentences. The free pass runs again. When it is clean, a short page is done. A long or public piece goes on to the paid checks: a brief check that asks whether a cold reader gets the point, and an editorial panel review.",
     caption="The free pass runs until it is clean. Fix structure first, then paragraphs, then sentences. The paid checks are for long or public pieces, and only after the free pass passes.") %}
{{ line("types", "M80 100H270") }}
{{ line("tests", "M270 100H620") }}
{{ line("release", "M270 116H390l70 70H620") }}
{{ loop("M270 100V54l-10 -10H90l-10 10V72") }}
{{ note(200, 28, "findings: fix, then run it again") }}
{{ stop(80, 100) }}
{{ stop(270, 100, lines=2) }}
{{ stop(620, 100) }}
{{ stop(620, 186) }}
{{ label(80, 134, "A draft") }}
{{ label(270, 150, "The free pass", ["lint, then clarity;", "no model, no cost"]) }}
{{ label(620, 134, "Done", "a short page") }}
{{ label(620, 220, "Paid checks", "long or public pieces") }}
{{ note(445, 88, "clean", "muted mid") }}
{% endcall %}

Fixes go from the top down, because sentence fixes made one at a time make flow worse. Each section should do one job, and each paragraph should move its section forward. Only then come the sentences: the `fail` tier first, then a reread of the `read` tier. The skill also warns against gaming the measure: adding "This" to the front of every sentence lowers the jump count and makes the prose worse.

Two rules protect the facts while the words change. The first is that a fix never changes a number, a version, a command or a check id to make a sentence read better. The second is that text quoting the standard keeps its exact wording, even when the clarity rules flag it.

## The paid checks

The paid checks spend model calls, and each one prints an estimate and asks before it runs.

- **A brief check.** A brief names the reader, the one point, the takeaways and the facts that must survive. `arghos check --brief-map … --panel` asks whether a cold reader comes away with them, at about 11 model calls a document.
- **An editorial panel.** `arghos review` has a set of editorial lenses read the piece and report located defects, which a chair sorts into must-fix and should-fix. The skill puts a run at about $0.60. The panels live in a local folder that git ignores.

## How this site uses it

Every page of this site was checked with both free commands before it was published here. The owner's bar for each page is no lint findings and nothing in the `fail` tier. Comma tails and clause chains stay low. The report that came with this first draft lists each page's numbers.

{{ tag("proposal") }} A short step in CI could run `arghos check --require sentences,flow` over changed docs. That step would turn prose checking from a convention into a gate.

{% call sources() %}
`.claude/skills/prose-check/SKILL.md`, `.claude/skills/prose-check/writing-rules.md`, `CLAUDE.md` (Checking prose)
`arghos --version` and both free commands, run on every page on December 24, 2026
arghos: `README.md` (What it can check)
{% endcall %}
