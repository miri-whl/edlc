---
title: Name the values you return
description: A lesson on tuple types: how two counts swapped by a caller pass strict type checking, which replacements stop the swap and which do not, and how one repository took on the rule with 96 findings.
---

# Name the values you return

`tuple[int, int]` says how many values a function returns and not what they mean. The order lives in the function's body or its docstring, and every caller has to remember it. This lesson shows what happens when one caller remembers it wrong, and which fixes stop that.

{% call status() %}
{{ tag("runs") }} The samples ran on December 30, 2026 under mypy 2.5.0 in strict mode and pyright 1.1.414. The rule that finds these types, `tuple-record`, is merged in house-rules and runs in miri-py's CI. No release has it yet: the latest is 0.3.0.
{% endcall %}

## A swap the type checker accepts

Here `tally` returns the passes first. The caller unpacks the failures first:

```python
def tally(results: list[bool]) -> tuple[int, int]:
    passed = sum(results)
    return passed, len(results) - passed


def report(results: list[bool]) -> str:
    failed, passed = tally(results)
    return "clean" if failed == 0 else f"{failed} failed"
```

{% call figure(172,
     title="How a swapped pair turns three failures into a clean report",
     desc="Two columns of two boxes. On the left, what tally returns: passed is 0 in the first place and failed is 3 in the second. On the right, what the caller reads: failed is 0 from the first place and passed is 3 from the second. Lines join the boxes by place, so each value arrives under the other name.",
     caption="A tuple matches values by place. All three tests failed, and the caller reads 0 failures.") %}
{{ label(170, 26, "tally returns") }}
{{ label(566, 26, "the caller reads") }}
<path class="map-axis" d="M270 66H466M270 126H466"/>
<rect class="map-chip types" x="70" y="44" width="200" height="44" rx="6"/>
<rect class="map-chip types" x="70" y="104" width="200" height="44" rx="6"/>
<rect class="map-chip rules" x="466" y="44" width="200" height="44" rx="6"/>
<rect class="map-chip rules" x="466" y="104" width="200" height="44" rx="6"/>
{{ label(170, 71, "passed: 0") }}
{{ label(170, 131, "failed: 3") }}
{{ label(566, 71, "failed: 0") }}
{{ label(566, 131, "passed: 3") }}
{{ note(368, 56, "first place") }}
{{ note(368, 116, "second place") }}
{% endcall %}

We ran `report` on three failing tests, and it returned "clean". Both type checkers found nothing wrong, because both values are integers. A swap of an integer and a string would have been an error. The danger is in places that share a type.

## Use a class with named fields

A frozen dataclass gives each value a name. It also gives the question "is this run clean?" one place to live, where a tuple leaves each caller to work it out again:

```python
@dataclass(frozen=True, kw_only=True)
class Tally:
    passed: int
    failed: int

    def is_clean(self) -> bool:
        return self.failed == 0


def tally(results: list[bool]) -> Tally:
    passed = sum(results)
    return Tally(passed=passed, failed=len(results) - passed)
```

The caller now asks `tally(results).is_clean()` and has no order to remember. Some replacements close less of the gap than they seem to. We tried the same swap on each:

{% call table("What the function returns", "Swapped where the caller unpacks it", "Swapped where it is built") %}
`tuple[int, int]` | Accepted | Accepted
A `NamedTuple` | Accepted: it still unpacks by place | Accepted when built by place
A frozen dataclass | Error: it does not unpack | Accepted: `Tally(3, 0)` still works
A frozen dataclass with `kw_only=True` | Error | Error: the fields must be named
{% endcall %}

A type alias such as `Counts = tuple[int, int]` changes nothing, because it names the tuple and not its places.

**The lesson:** return a class with named fields when a function returns more than one thing, and add `kw_only=True` when two fields share a type.

## Take on the rule without stopping work

[`tuple-record`](../../tools/house-rules/python/tuple-record/index.html) flags a tuple type with two or more places. It leaves alone a sequence of one type, such as `tuple[Path, ...]`, and a tuple used as a mapping's key. It reads types only, so it misses a function with no return type that ends in `return low, high`.

The rule found 96 of these types in the miri packages on December 29, 2026. Nobody stopped to fix them all. The count became the rule's [ceiling](../../guardrails/index.html#how-a-ceiling-works), and it was down to 91 a day later. The code of house-rules itself was cleared before the rule was merged, so none of the 96 were there.

The same check runs as an edit hook for Claude Code. An agent that writes a new tuple type is told at that edit, while the function is still in front of it.

{% call sources() %}
miri-py: [`tuple-record.md`](https://github.com/miri-whl/miri-py/blob/main/house-rules/src/house_rules/docs/rules/tuple-record.md), the rule's page, with every example it is tested on
miri-py: `house-rules.toml` and its git history for the ceilings, `.github/workflows/ci.yml`, `house-rules/CHANGELOG.md`, read on December 30, 2026
The samples on this page, run on December 30, 2026 with mypy 2.5.0 (`--strict`) and pyright 1.1.414
{% endcall %}
