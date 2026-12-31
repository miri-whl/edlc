---
title: pyright and basedpyright
description: Why we run a second Python type checker beside mypy, the two ways we set it up, and a small test that shows what each checker reports.
---

# pyright and basedpyright

pyright is Microsoft's type checker for Python, and basedpyright is a fork of it with extra rules. We run one or the other beside [mypy](../mypy/index.html), and each has a narrow job.

{% call status() %}
{{ tag("runs") }} miri-py runs basedpyright 1.40.3, which reported 0 errors on December 24, 2026. A larger Python service, whose code is private, runs pyright 1.1.409. We read its config on December 30, 2026 and ran the sample below the same day.
{% endcall %}

## Two setups

{% call table("", "miri-py", "The larger service") %}
Checker | basedpyright | pyright
Mode | Every rule off except three | `basic`, with a missing `match` case as an error
Job | Find tests that the declared types already answer | Catch what the service's mypy settings leave out
Held at | 0 | 15 findings in the service and 28 in its client library, and falling
Runs | The Stop hook and CI | The commit hook and CI
{% endcall %}

## Why basedpyright runs beside mypy

miri-py switches almost all of basedpyright off on purpose. Its config says it is "not a second type checker: mypy is that". In that config, `typeCheckingMode` is off, and only three rules are on:

- `reportUnnecessaryIsInstance`, an `isinstance` the declared type already answers;
- `reportUnnecessaryComparison`, a comparison whose result the types already fix;
- `reportUnnecessaryContains`, an `in` test the types already decide.

mypy cannot report any of these. Each one marks code that re-checks a value instead of trusting its type, and CI holds the count at 0.

basedpyright also powers the isinstance audit. The audit copies the sources to a temporary folder, wraps the first argument of every `isinstance` call in `reveal_type(...)`, type-checks the copy and sorts the calls by the type it reports.

## What pyright catches when mypy ignores None

The larger service holds mypy at zero errors. Its mypy config also sets `strict_optional = false`, and with that setting mypy does not report a value that may be `None`. pyright still does.

We wrote a short file with three mistakes and ran both checkers on it:

```
def label(devices: dict[str, Device], key: str) -> str:
    return find(devices, key).name      # find() may return None


def size(name: str | None) -> int:
    return len(name)                    # name may be None


def word(state: State) -> str:
    match state:                        # State.CLOSED is missing
        case State.OPEN:
            return "open"
    return "?"
```

{% call table("Mistake", "mypy, `strict_optional` off", "mypy, `strict_optional` on", "pyright, `basic`") %}
An attribute of a value that may be `None` | missed | found | found
A `None` passed to `len` | missed | found | found
A `match` with a missing case | found | found | found
{% endcall %}

The missing case needs a setting in both tools: `exhaustive-match` in mypy and `reportMatchNotExhaustive` in pyright.

**The lesson:** zero errors describes the settings as much as the code. If you can turn `strict_optional` on, mypy finds these mistakes by itself. If old code makes that too large a step, a second checker with a falling baseline covers the gap until you can.

## Count warnings the same way everywhere

pyright sorts its findings into errors and warnings, and a plain run of the service's wrapper counts errors only. The gate counts both. A person who measures without the warning level reads a lower number, and a baseline set to that number blocks the next commit.

The service and its client library each have their own baseline. [Keep a ratchet honest](../../../lessons/ratchets/index.html) tells what happened when they shared one.

{% call sources() %}
miri-py: `pyproject.toml` (`[tool.basedpyright]`), `.github/workflows/ci.yml`, `scripts/isinstance_audit.py`
The larger service's pyright config, mypy config, commit hooks and baseline file, read on December 30, 2026
The sample file, run on December 30, 2026 with mypy 1.20.2 and pyright 1.1.409
[pyright](https://github.com/microsoft/pyright) and [basedpyright](https://docs.basedpyright.com/), their own documentation
{% endcall %}
