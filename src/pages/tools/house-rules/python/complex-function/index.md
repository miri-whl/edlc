---
title: complex-function: a house rule for Python
description: The house rule complex-function: why a linter's complexity limit lets new complex functions in, how the rule counts them instead, how to turn it on, and how to fix a finding.
---

# `complex-function`

A function with more paths through it than the limit the repository sets.

{% call status() %}
{{ tag("runs") }} Merged in house-rules and run in miri-py's CI. It comes in the next release, so 0.3.0 does not have it. Severity: warning. Revision: 1.
{% endcall %}

house-rules prints this message beside each finding, here for a function named `shipping_days`:

> shipping_days has a complexity of 11, above 10. Give its parts functions of their own.

## Why it's a rule

Complexity is the number of paths through a function. Each path needs a test, and a reader has to hold them all at once.

Ruff can already limit complexity with its rule C901. That limit has to be as high as the worst function you have, or the build fails on old code. Every new function below the worst one then passes. This rule counts the complex functions and holds the count at a [ceiling](../../../../guardrails/index.html#how-a-ceiling-works), so a new one fails even when a worse one already exists.

{% call figure(200,
     title="What each limit lets through",
     desc="Two bars show the complexity of two functions. The old function reaches 18. The new function reaches 11. A line at 18 marks Ruff's limit, set at the worst function, and neither bar crosses it. A line at 10 marks the house rule's threshold, and both bars cross it, so the count goes from 1 to 2.",
     caption="Ruff's limit sits at the worst function, so the new one passes. The house rule counts two functions above 10 where its ceiling allows one.") %}
<path class="map-axis" d="M430 34V162M654 34V162"/>
{{ note(430, 24, "threshold: 10") }}
{{ note(654, 24, "Ruff's limit: 18") }}
{{ label(136, 71, "Old function", align="end") }}
<rect class="map-chip types" x="150" y="46" width="504" height="40" rx="6"/>
{{ label(290, 71, "complexity 18") }}
{{ label(136, 131, "New function", align="end") }}
<rect class="map-chip rules" x="150" y="106" width="308" height="40" rx="6"/>
{{ label(290, 131, "complexity 11") }}
{{ note(430, 186, "over 10: two functions, and the ceiling is 1") }}
{% endcall %}

We ran both tools on this case. Ruff, with its limit at 18, printed "All checks passed!". `house-rules check` failed with `complex-function: 2 of 1 (over-ceiling)`.

## What it finds

It counts complexity as Ruff counts it. A function starts at 1, and each of these adds 1:

- an `if`, an `elif`, a `for`, a `while` or an `except`
- a `case`, except a last one that matches anything
- the `else` of a `try`
- a function defined inside it, which also adds its own branches

A function counts when its number is above the threshold. One exactly at the threshold does not.

<p class="verdict bug">Flagged</p>

```python
# Complexity 11: eight countries, two options, and 1 to start.
def shipping_days(country: str, express: bool, weekend: bool) -> int:
    if country == "US":
        days = 3
    elif country == "CA":
        days = 5
    elif country == "MX":
        days = 6
    elif country == "GB":
        days = 7
    elif country == "FR":
        days = 8
    elif country == "DE":
        days = 8
    elif country == "JP":
        days = 10
    elif country == "AU":
        days = 12
    else:
        days = 15
    if express:
        days = days // 2
    if weekend:
        days += 1
    return days
```

## Turn it on

The rule is off until a repository sets a threshold:

1. Add the threshold to `house-rules.toml`. Ruff's own default is 10.

    ```toml
    [complexity]
    threshold = 10
    ```

2. Run `house-rules baseline complex-function`. It records how many functions are above the threshold today.
3. Commit both.

After that, `check` fails when a change adds a complex function, and it says to lower the ceiling when one is split. If you change the threshold, run `baseline` again.

miri-py turned it on with 19 such functions on December 28, 2026. By December 30 it had none.

## How to fix a finding

Give each part of the work a function with a name of its own. A chain of `if` tests on one value can become a table:

<p class="verdict fix">Left alone</p>

```python
# Complexity 3.
DAYS = {"US": 3, "CA": 5, "MX": 6, "GB": 7, "FR": 8, "DE": 8, "JP": 10, "AU": 12}
ELSEWHERE = 15


def shipping_days(country: str, express: bool, weekend: bool) -> int:
    days = DAYS.get(country, ELSEWHERE)
    if express:
        days = days // 2
    if weekend:
        days += 1
    return days
```

Both versions gave the same answer for all 36 inputs we tried.

## When a finding is deliberate

Don't split a function only to lower the number. A `match` with one short `case` for each kind can be clearer whole. Mark that function with `# ast-grep-ignore: complex-function` on the line above its `def`. The finding is then listed and not counted.

The editor's config from `house-rules config` leaves this rule out. ast-grep only finds the functions, and the runner does the counting.

<nav class="near" aria-label="Other rules">
<a href="../tuple-record/index.html">Previous: <code>tuple-record</code></a>
</nav>

{% call sources() %}
miri-py at commit `352b6cd`: [`complexity.py`](https://github.com/miri-whl/miri-py/blob/352b6cdd2406297f1a5b308ee54d1436a322e396/house-rules/src/house_rules/complexity.py), [`complex-function.yml`](https://github.com/miri-whl/miri-py/blob/352b6cdd2406297f1a5b308ee54d1436a322e396/house-rules/src/house_rules/measured/complex-function.yml), [`configuration.md`](https://github.com/miri-whl/miri-py/blob/352b6cdd2406297f1a5b308ee54d1436a322e396/house-rules/src/house_rules/docs/configuration.md#hold-the-number-of-complex-functions), and the git history of `house-rules.toml` for the counts
The samples on this page, run with Ruff and house-rules on December 30, 2026
{% endcall %}
