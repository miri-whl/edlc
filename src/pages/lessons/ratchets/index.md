---
title: Keep a ratchet honest
description: Lessons on holding a count that may only fall: how a baseline that covered the wrong code let two checks pass whatever changed, and what changed once each source tree had its own number.
---

# Keep a ratchet honest

A ratchet records how many findings a check has today and fails any change that adds more. The [guardrails page](../../guardrails/index.html#how-a-ceiling-works) shows how one works. These lessons are about the number itself: what it counts, who may raise it and how it can stop meaning anything.

{% call status() %}
{{ tag("runs") }} The counts come from the git history of one baseline file, read on December 30, 2026. The file belongs to a Python service and its client library. It changed 126 times on the main line between December 20, 2025 and December 29, 2026. The code is private.
{% endcall %}

## Count the code the baseline covers

The service had one baseline per check, measured over two source trees together: the service and its client library. CI ran each check on the service alone. It then compared a count of part of the code with a baseline for all of it.

{% call figure(214,
     title="A count of one tree against a baseline for two",
     desc="Two bars drawn to the same scale. The top bar is the baseline: 547 code smells, made of 442 in the service and 105 in the client library. The bottom bar is what CI counted: 442 in the service only. The missing 105 is marked as the gap that CI reported as fixed.",
     caption="Nobody had fixed anything. CI never looked at the client library, and it reported the 105 findings there as an improvement.") %}
{{ label(136, 53, "Baseline", align="end") }}
<rect class="map-chip types" x="150" y="24" width="440" height="48" rx="6"/>
<rect class="map-chip rules" x="594" y="24" width="105" height="48" rx="6"/>
{{ label(370, 53, "service: 442") }}
{{ label(646, 53, "library: 105") }}
{{ label(136, 125, "CI's count", align="end") }}
<rect class="map-chip types" x="150" y="96" width="440" height="48" rx="6"/>
{{ label(370, 125, "service: 442") }}
<path class="map-axis" d="M594 104V160H699V104"/>
{{ note(646, 184, "reported as fixed", "mid") }}
{% endcall %}

On every run, CI printed "Fixed 105 code smells!" about code that had not changed. Two other checks were worse off. All 348 docstring findings and all 61 logging findings were in the client library. CI counted zero of each and compared the zeros with 348 and 61. In CI, a change to the service needed more than 348 new docstring findings to fail, and no change to the library could fail either check.

On September 23, 2026 seven checks got one baseline per tree and a CI step per tree. Two others had been split six days earlier. Each pair of new numbers added up to the old one, so the change forgave nothing. The script now picks the baseline from the folder it scans, and it stops when that folder has no baseline.

**The lesson:** one baseline covers one scope, and the check works out which baseline to use from the scope it was given. Treat an improvement on unchanged code as a bug in the check.

## A number that goes up is not a ratchet

We counted every change to the nine baselines that were split, before and after.

{% call table("Check", "Before: changes", "Before: raised", "After: changes", "After: raised") %}
Code smells | 33 | 12 | 34 | 0
Loose types | 27 | 12 | 25 | 0
Type errors | 26 | 11 | 11 | 1
Enum candidates | 28 | 10 | 17 | 0
Unnamed strings | 26 | 9 | 24 | 0
Docstrings | 26 | 7 | 7 | 0
Suppression comments | 19 | 7 | 18 | 0
Logging style | 28 | 3 | 4 | 0
Pydantic misuse | 5 | 1 | 2 | 0
**All nine** | **218** | **72** | **142** | **1**
{% endcall %}

Before the split, one change in three raised a number. After it, one in 142 did. The split may not be the only cause. On October 10 the repository also wrote down who may change a baseline, and we cannot separate the two effects. Some of the 72 rises may also have been fair, such as a checker that had learned to find more. The history records the number and not always the reason.

**The lesson:** read the history of your baselines. If they rise often, they record the debt and do not limit it.

## Say who may raise the number

An agent told to make CI pass has an easy way to do it: edit the baseline. The written rule closes that door, and it is short:

- **Lowering is allowed.** Use only a count from the full run, never from one file.
- **Everything else needs a yes from the owner.** That covers a higher number, a wider threshold, a narrower folder and a removed check.
- **The yes names the change.** "Make CI green" is not permission. The reason goes in the commit message.

Narrowing the scanned folders counts as loosening, because a smaller scope lowers the count without fixing anything.

This rule is a convention: a person or a reviewer has to notice the edit. {{ tag("convention") }}

## Leave no slack in a new ratchet

The older checks warn at 3 findings over the baseline and block only above 5. A change can therefore add a few findings and still pass. Every check added since then blocks at the first new finding.

**The lesson:** start a new ratchet with no allowance. The baseline already forgives the old code.

## Fix the settings along with the number

A count means something only with the settings that made it. On one folder, the docstring check found 2,798 issues at its low severity setting and none at medium. A baseline measured at one setting and checked at the other is either useless or impossible to pass.

**The lesson:** measure a baseline with the same command that enforces it. [Keep one copy of each check](../one-check/index.html) covers how the commands drift apart.

{% call sources() %}
The git history of the service's baseline file, main line only, December 20, 2025 to December 29, 2026, counted by a script on December 30, 2026
The commit of September 23, 2026 that split the baselines, for the CI message and the docstring counts
The service's written rule for baselines, added October 10, 2026
{% endcall %}
