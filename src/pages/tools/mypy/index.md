---
title: mypy, basedpyright and the plugin interface
description: Our mypy configuration and why each part is there, the narrow job basedpyright does beside it, and a proposal for a mypy plugin that checks house rules needing real types.
---

# mypy, basedpyright and the plugin interface

mypy is miri-py's type checker, and CI holds it at zero errors. basedpyright runs beside it with three rules only. This page explains the configuration of both, then proposes a mypy plugin for the house rules that need real types.

{% call status() %}
{{ tag("runs") }} mypy 1.14.1 and basedpyright, run on December 24, 2026. mypy reported no issues in 414 source files, and basedpyright reported 0 errors. {{ tag("proposal") }} The plugin in the last sections is not built in miri-py.
{% endcall %}

## The mypy configuration, and why each part is there

The settings live in `[tool.mypy]` in `pyproject.toml`, and each unusual one has a comment saying why. Three of those settings each carry a lesson.

{% call entry() %}
The Pydantic plugin | `plugins = ["pydantic.mypy"]`. Without it mypy cannot read `Field(default=...)` and reports every optional field as a missing argument. That was 209 of 378 errors, none of them real.
Two source roots | `mypy_path = ["src", "miri-framework/src"]`. Without both roots, mypy cannot resolve the framework package, and that gap once produced 118 phantom errors.
No incremental cache | `incremental = false`. The Pydantic plugin and mypy's cache disagree, and a warm run crashed inside the plugin while a cold run was clean. A cold check takes 5.5 seconds against 1.6 with the cache, and the comment judges a checker that works every time worth the difference.
{% endcall %}

The rest of the configuration is strict. Untyped and partly typed functions are errors, as are untyped decorators, implicit `Optional`, redundant casts, unused `type: ignore` comments, unreachable code and comparisons between types that can never be equal.

The commit hook runs `make mypy-check` over both source trees, and CI runs mypy with a ceiling of 0. The CI step also fails if mypy crashes, because a crashed run reports no error count at all.

## Why basedpyright runs beside it

basedpyright is a second type checker, and miri-py switches almost all of it off on purpose. Its config says it is "not a second type checker: mypy is that". In that config, `typeCheckingMode` is off, and only three rules are on:

- `reportUnnecessaryIsInstance`, an `isinstance` the declared type already answers;
- `reportUnnecessaryComparison`, a comparison whose result the types already fix;
- `reportUnnecessaryContains`, an `in` test the types already decide.

mypy cannot report any of these. Each one marks code that re-checks a value instead of trusting its type, and CI holds the count at 0.

basedpyright also powers the isinstance audit. The audit copies the sources to a temporary folder, wraps the first argument of every `isinstance` call in `reveal_type(...)`, type-checks the copy and sorts the calls by the type it reports. That is a house rule that needs real types, and it shows the idea behind the plugin proposal below.

## The plugin interface {{ tag("proposal") }}

Some rules we want are about the type of a value, and a syntax rule cannot see a type. ast-grep knows an enum only by its naming style. Its rule `enum-no-str-alias` therefore misses an enum named in capitals and would flag a class that only looks like one. mypy, by contrast, already works out every type while it checks the code. Its plugin interface lets a plugin register a function for a given function or method. mypy calls that function at each use, and the argument types are already inferred.

{% call figure(196,
     title="How a mypy plugin would check a typed house rule",
     desc="mypy reads the source and infers the type of every expression. At each call to a function the plugin registered, such as hasattr, mypy calls the plugin's hook with the inferred argument types. The hook reports an error with its own error code when the first argument is a Pydantic model. The error goes through the same mypy step that CI already holds at zero.",
     caption="A typed house rule as a mypy plugin. It adds no new tool and no new CI step.") %}
{{ line("types", "M90 60H650") }}
{{ line("release", "M270 76H650") }}
{{ stop(90, 60) }}
{{ stop(270, 60, lines=2) }}
{{ stop(460, 60, lines=2) }}
{{ stop(650, 60, lines=2) }}
{{ label(90, 110, "mypy infers types", "even across files") }}
{{ label(270, 110, "The hook runs", ["at each call, with", "the types known"]) }}
{{ label(460, 110, "An error", ["[house-model-attr], when", "the type is a model"]) }}
{{ label(650, 110, "The mypy gate", "held at 0") }}
{{ key(16, 179, "types", "mypy today") }}{{ key(148, 179, "release", "The proposed plugin") }}
{% endcall %}

### What a plugin could check for us

- **Attribute probes on a model.** `hasattr` or `getattr` on a Pydantic model, which always has its fields. A syntax rule cannot tell a model from any other object.
- **Enum comparisons outside the enum.** The "ask the object" pattern, checked by the real type of the value instead of the name of its class.
- **Layer boundaries by type.** A rule such as "this layer passes a database session on and never calls it", which an import rule cannot express.

### A sketch that runs

This plugin checks the first rule. It was written for this page and run against a small sample file with mypy 1.14.1. It flagged `hasattr` on a model. It also flagged the same call on a model read out of a dict, where only the inferred type says the value is a model. A call on `object` it left alone.

```
from collections.abc import Callable

from mypy.errorcodes import ErrorCode
from mypy.plugin import FunctionContext, Plugin
from mypy.types import Instance, Type, get_proper_type

MODEL_ATTR = ErrorCode("house-model-attr", "hasattr or getattr on a Pydantic model", "House")
MODEL_BASE = "pydantic.main.BaseModel"


def _is_model(value: Type) -> bool:
    proper = get_proper_type(value)
    return isinstance(proper, Instance) and proper.type.has_base(MODEL_BASE)


def _attr_on_model(ctx: FunctionContext) -> Type:
    if ctx.arg_types and ctx.arg_types[0] and _is_model(ctx.arg_types[0][0]):
        ctx.api.fail("A Pydantic model always has its fields", ctx.context, code=MODEL_ATTR)
    return ctx.default_return_type


class HouseRules(Plugin):
    def get_function_hook(self, fullname: str) -> Callable[[FunctionContext], Type] | None:
        if fullname in ("builtins.hasattr", "builtins.getattr"):
            return _attr_on_model
        return None


def plugin(version: str) -> type[Plugin]:
    return HouseRules
```

A project enables it by adding the module to mypy's `plugins` list beside `pydantic.mypy`. Each rule has its own error code. A team can switch one rule off, and a reviewer can see which rule fired.

### What a trial elsewhere found

An internal proposal tried the same technique on another codebase. In that trial, a 37-line plugin with two rules found the same 13 violations as a 2,971-line hand-written checker. It also found one the checker documented as a blind spot: a call through an object defined in another file. A Pylint checker written for the same rule found none, because Pylint does not use a parameter's annotation. The plugin took 16 seconds on its first run and 0.6 seconds after that. The plugin and the checker were not like for like, because the larger checker also covered imports and other cases.

### Costs and risks

- mypy's plugin interface is not a stable public API, and it can change between releases. `poetry.lock` pins mypy, so a change would show up as work during an upgrade.
- A plugin runs inside mypy, so a slow hook slows every type check, including the one in the commit hook.
- The rules would live in two places: syntax rules in house-rules, typed rules in the plugin. The proposal suggests shipping both from one versioned package so that a repository adopts them together.

### Open questions

- Should the plugin ship inside the house-rules wheel, or as its own package?
- Can the ceiling idea carry over? mypy has no per-rule ceiling, so a typed rule would either start at zero or need a runner that counts its error code.
- Which rule goes first? The model-attribute rule is the smallest, and the enum rule would replace a name heuristic.

{% call sources() %}
`pyproject.toml` (`[tool.mypy]`, `[tool.basedpyright]`), `poetry.lock`, `make/lint.mk` (target `mypy-check`), `.github/workflows/ci.yml` (step "Types")
`scripts/isinstance_audit.py` (module docstring)
mypy and basedpyright, run on December 24, 2026; the plugin sketch, run on a sample file the same day
An internal proposal for house rules with ast-grep and a mypy plugin, December 23, 2026, with its prototypes
[Extending and integrating mypy](https://mypy.readthedocs.io/en/stable/extending_mypy.html), the mypy documentation
{% endcall %}
