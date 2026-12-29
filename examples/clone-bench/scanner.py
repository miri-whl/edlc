#!/usr/bin/env python3
"""Report: code that wants a base class, a generic, a mixin or one shared function.

WHY THIS EXISTS. A checker that hashes identical *lines*, or one that blanks only local names and
literals, cannot see two methods that are the same algorithm over differently named fields:
``customer_id=customer.customer_id`` against ``product_id=product.product_id`` differ in every
attribute and keyword name. That is the shape of a parallel class family
(``OrdersByCustomerResponse`` / ``OrdersByProductResponse`` / ...), and the one a template (a
``Generic[T]`` function, a Protocol, a base class) removes.

This is the prototype measured in the clone benchmark. It detects; its main value there was its
ranking (estimated lines a fix would remove) and its notes on public shape.

KINDS (each line of output starts with its kind code):

- ``M`` same body: functions or methods whose bodies match. Three tiers, strongest wins:
  ``exact`` (identical AST), ``norm`` (local names and literals blanked; attributes and keywords
  kept), ``deep`` (attribute names, keyword names, argument names blanked too). A ``deep`` group is
  then graded by HOW its members differ: ``stem`` (the differing identifiers are one entity word
  swapped, customer→product: a parallel family), ``type`` (only class names differ: a TypeVar
  generic), ``literal`` (only constants differ: one function with a parameter or a spec), or
  ``fields`` (unrelated field names: usually two boundary copies that happen to have the same
  size; low confidence). Then a ``near`` pass: a same-named method whose deep token stream is at
  least 90% like a group member's joins that group (shown with ``~``), so a copy that wraps one
  value in an extra call is not lost.
- ``F`` parallel class family: three or more annotated fields, the same annotations in order,
  names equal once one entity word is swapped (``customer_id, customer_name, order_count``
  against ``product_id, product_name, order_count``). ``G`` is the generic case: same field names,
  and annotations that differ only in one class name (``items: list[CustomerOut]`` against
  ``items: list[ProductOut]``): a ``Generic[T]`` model.
- ``D`` repeated declaration: the same ``Field(...)`` declaration (name, annotation, value) in
  three or more classes, or the same ``model_config = ...`` in three or more: an ``Annotated``
  alias or a config base.
- ``R`` route-handler windows: three consecutive statements, local names blanked, repeated in
  route modules of three or more files.

PUBLIC SHAPE. A member is ``public`` when its path matches ``--public`` (by default: a models or
schemas module, or anything under an ``api`` or ``sdk`` directory), or it is a route handler. A base
class with fields changes a public model's JSON key order and its OpenAPI schema (Pydantic puts
inherited fields first), and renaming a public field breaks clients. So for a public family the
advice is a generic *function* or Protocol behind unchanged classes, never a field-bearing base.

PACKAGES. The first path component under the scanned root is a package. A group that spans two
packages that ship separately (a server and its client library) counts only the copies within one
package as removable.

Stdlib only (Python 3.11+); read-only; exits 0. ``migrations/versions``, ``tests``, ``.generated``
and ``__pycache__`` are skipped::

    python3 -I scanner.py DIR [DIR ...] [--json out.json] [--top 40] [--public REGEX]
"""

from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import json
import re
import sys
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final

SKIP_PARTS: Final = ("migrations/versions", "/tests/", ".generated", "__pycache__", "/test_")
MIN_FN_LINES: Final = 5  # a body shorter than this is not worth a shared template
MIN_DEEP_NODES: Final = 45  # a deep (all identifiers blanked) skeleton smaller than this is noise
NEAR_RATIO: Final = 0.9  # deep-token similarity for a near-identical sibling method
NEAR_MAX_BUCKET: Final = 60  # skip names so common (list, get, delete) that pairwise compare is noise
MIN_FIELDS: Final = 3
MIN_DECL_COPIES: Final = 3
WINDOW: Final = 3
MIN_WINDOW_LINES: Final = 5
MIN_WINDOW_FILES: Final = 3
STEM_MAX_PAIRS: Final = 2  # word swaps one member may make against the first (customer→product, cust→prod)
HTTP_VERBS: Final = frozenset({"get", "post", "put", "patch", "delete", "head", "options"})
DEFAULT_PUBLIC: Final = r"(^|/)(models?|schemas?)(/|\.py$)|(^|/)(api|sdk)/"
CAMEL_RE: Final = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")
GENERIC_WORDS: Final = frozenset({"id", "name", "count", "s", "data", "result", "response", "is"})

Token = tuple[str, str]


@dataclass(frozen=True, kw_only=True, slots=True)
class Member:
    """One site in a group."""

    path: str
    line: int
    end: int
    name: str
    lines: int
    public: bool


@dataclass(kw_only=True, slots=True)
class Group:
    """A candidate: what repeats, where, and what the fix would be."""

    kind: str
    tier: str
    label: str
    members: list[Member]
    saved: int
    fix: str
    public: bool
    note: str = ""
    extra: dict[str, str] = field(default_factory=dict)


# --------------------------------------------------------------------------- parsing


def python_files(roots: list[str]) -> Iterator[Path]:
    """Yield the .py files under the roots, skipping frozen and generated trees."""
    for root in roots:
        for path in sorted(Path(root).rglob("*.py")):
            text = "/" + path.as_posix()
            if not any(part in text for part in SKIP_PARTS):
                yield path


def without_docstring(body: list[ast.stmt]) -> list[ast.stmt]:
    """Drop a leading docstring."""
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        return body[1:]
    return body


def span(node: ast.AST) -> int:
    """Source lines a node covers."""
    start: int = getattr(node, "lineno")
    return (getattr(node, "end_lineno", None) or start) - start + 1


def words(identifier: str) -> list[str]:
    """Split snake_case and CamelCase into lowercase words."""
    out: list[str] = []
    for part in identifier.split("_"):
        out.extend(w.lower() for w in CAMEL_RE.findall(part))
    return out


def is_type_name(name: str) -> bool:
    """CapWords and not UPPER_CASE: a class, by convention."""
    return name[:1].isupper() and not name.isupper()


def tokens(node: ast.AST) -> Iterator[Token]:
    """Flatten a node into (category, value) tokens, in a fixed order."""
    yield ("T", type(node).__name__)
    for name, value in ast.iter_fields(node):
        if name in {"ctx", "type_comment", "kind"}:
            continue
        if isinstance(value, ast.AST):
            yield from tokens(value)
        elif isinstance(value, list):
            yield ("L", str(len(value)))
            for item in value:
                if isinstance(item, ast.AST):
                    yield from tokens(item)
                else:
                    yield ("const", repr(item))
        elif value is None:
            yield ("N", "")
        else:
            yield (leaf_category(node, name, value), str(value))


def leaf_category(node: ast.AST, field_name: str, value: object) -> str:
    """Name the kind of identifier a leaf is, so tiers can blank some and keep others."""
    if isinstance(node, ast.Name):
        return "type" if is_type_name(str(value)) else "name"
    if isinstance(node, ast.Attribute):
        return "type" if is_type_name(str(value)) else "attr"
    if isinstance(node, ast.keyword):
        return "kw"
    if isinstance(node, ast.arg):
        return "arg"
    if isinstance(node, ast.Constant):
        return "const"
    return "id"


BLANK_BY_TIER: Final = {
    "exact": frozenset(),
    "norm": frozenset({"name", "const", "arg"}),
    "deep": frozenset({"name", "const", "arg", "attr", "kw", "type", "id"}),
}


def fingerprint(toks: list[Token], tier: str) -> str:
    """Hash the token stream with the tier's categories blanked."""
    blank = BLANK_BY_TIER[tier]
    flat = "\x1f".join(f"{c}:{'_' if c in blank else v}" for c, v in toks)
    return hashlib.md5(flat.encode(), usedforsecurity=False).hexdigest()


# --------------------------------------------------------------------------- functions


@dataclass(frozen=True, kw_only=True, slots=True)
class Fn:
    """A function or method, flattened."""

    member: Member
    toks: tuple[Token, ...]
    route: bool
    owner: str


def is_route(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """A FastAPI handler: decorated with ``<router>.<verb>(...)``."""
    for dec in fn.decorator_list:
        call = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(call, ast.Attribute) and call.attr in HTTP_VERBS:
            return True
    return False


def collect_functions(path: Path, tree: ast.Module, public_file: bool) -> list[Fn]:
    """Every top-level function and method (not nested functions), with its body tokens."""
    found: list[Fn] = []

    def visit(body: list[ast.stmt], owner: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                visit(node.body, node.name)
            elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                stmts = without_docstring(node.body)
                if not stmts or all(isinstance(s, ast.Pass | ast.Raise) for s in stmts):
                    continue
                lines = sum(span(s) for s in stmts)
                if lines < MIN_FN_LINES:
                    continue
                toks: list[Token] = [("L", str(len(node.args.args)))]
                for s in stmts:
                    toks.extend(tokens(s))
                route = is_route(node)
                found.append(
                    Fn(
                        member=Member(
                            path=str(path),
                            line=node.lineno,
                            end=node.end_lineno or node.lineno,
                            name=f"{owner}.{node.name}" if owner else node.name,
                            lines=lines,
                            public=public_file or route,
                        ),
                        toks=tuple(toks),
                        route=route,
                        owner=owner,
                    )
                )

    visit(tree.body, "")
    return found


def diff_grade(fns: list[Fn]) -> tuple[str, dict[str, str]]:
    """Say how the members of a deep group differ: stem, type, literal or fields."""
    base = fns[0].toks
    cats: dict[str, int] = defaultdict(int)
    swaps: set[tuple[str, str]] = set()
    stem_hits = 0
    other_ident = 0
    worst_member_swaps = 0
    for fn in fns[1:]:
        member_swaps: set[tuple[str, str]] = set()
        for (ca, va), (_, vb) in zip(base, fn.toks, strict=True):
            if va == vb:
                continue
            cats[ca] += 1
            if ca == "const":
                continue
            wa, wb = words(va), words(vb)
            if len(wa) == len(wb):
                pairs = {(a, b) for a, b in zip(wa, wb, strict=True) if a != b}
                if pairs and all(a not in GENERIC_WORDS or b not in GENERIC_WORDS for a, b in pairs):
                    swaps.update(pairs)
                    member_swaps.update((a.rstrip("s"), b.rstrip("s")) for a, b in pairs)
                    stem_hits += 1
                    continue
            other_ident += 1
        worst_member_swaps = max(worst_member_swaps, len(member_swaps))
    ident = sum(v for k, v in cats.items() if k != "const")
    info = {"differs": ",".join(f"{k}={v}" for k, v in sorted(cats.items()))}
    if not cats:
        return "identical", info
    if ident == 0:
        return "literal", info
    if set(cats) <= {"type", "const"}:
        info["swaps"] = ",".join(sorted(f"{a}->{b}" for a, b in swaps))[:120]
        return "type", info
    info["swaps_per_member"] = str(worst_member_swaps)
    if stem_hits and stem_hits >= 0.7 * ident and worst_member_swaps <= STEM_MAX_PAIRS:
        info["swaps"] = ",".join(sorted(f"{a}->{b}" for a, b in swaps))[:120]
        return "stem", info
    return "fields", info


FIX_BY_GRADE: Final = {
    "exact": "move to one shared function / base-class method",
    "norm": "one shared function taking the differing values (or a base-class method)",
    "identical": "move to one shared function / base-class method",
    "stem": "parallel family: a Generic[T] template function or Protocol + one function",
    "type": "a TypeVar-generic function / Generic[T] class",
    "literal": "one function parametrised by the literals (a spec record)",
    "fields": "probably leave: same shape, unrelated fields (boundary copies)",
}


def group_functions(fns: list[Fn]) -> list[Group]:
    """Group functions by body, strongest tier first; a function joins one group only."""
    groups: list[Group] = []
    taken: set[int] = set()
    group_of: dict[int, int] = {}
    for tier in ("exact", "norm", "deep"):
        buckets: dict[str, list[int]] = defaultdict(list)
        for i, fn in enumerate(fns):
            if i in taken:
                continue
            if tier == "deep" and len(fn.toks) < MIN_DEEP_NODES:
                continue
            buckets[fingerprint(list(fn.toks), tier)].append(i)
        for idxs in buckets.values():
            if len(idxs) < 2:
                continue
            members = [fns[i] for i in idxs]
            taken.update(idxs)
            grade = tier if tier != "deep" else diff_grade(members)[0]
            info = diff_grade(members)[1] if tier == "deep" else {}
            if tier == "deep" and grade in {"identical"}:
                grade = "norm"
            avg = sum(f.member.lines for f in members) // len(members)
            n = len(members)
            saved = (n - 1) * avg - (n if grade not in {"exact", "identical"} else 0)
            if grade == "fields":
                saved = 0
            routes = sum(f.route for f in members)
            same_name = len({f.member.name.rsplit(".", 1)[-1] for f in members}) == 1
            label = (
                "route handlers" if routes >= 2
                else "sibling methods" if same_name and all(f.owner for f in members)
                else "methods" if all(f.owner for f in members)
                else "functions"
            )
            public = any(f.member.public for f in members)
            note = ""
            if public and grade in {"stem", "type"}:
                note = "public names differ: keep the classes, share the algorithm"
            groups.append(
                Group(
                    kind="R" if routes >= 2 else "M",
                    tier=f"{tier}/{grade}" if tier == "deep" else tier,
                    label=label,
                    members=[f.member for f in members],
                    saved=max(saved, 0),
                    fix=FIX_BY_GRADE[grade],
                    public=public,
                    note=note,
                    extra=info,
                )
            )
            group_of.update({i: len(groups) - 1 for i in idxs})
    attach_near(fns, groups, group_of)
    return groups


def deep_seq(fn: Fn) -> list[str]:
    """The deep-blanked token stream, for a similarity ratio."""
    blank = BLANK_BY_TIER["deep"]
    return [f"{c}:{'_' if c in blank else v}" for c, v in fn.toks]


def attach_near(fns: list[Fn], groups: list[Group], group_of: dict[int, int]) -> None:
    """Near-identical sibling methods (same name, deep similarity >= NEAR_RATIO).

    A method one call away from a group (``served_name(w.warehouse_name)`` instead of
    ``c.customer_name``) joins that group, marked ``~``; two ungrouped ones form a ``near`` group.
    """
    by_name: dict[str, list[int]] = defaultdict(list)
    for i, fn in enumerate(fns):
        short = fn.member.name.rsplit(".", 1)[-1]
        if fn.owner and len(fn.toks) >= MIN_DEEP_NODES:
            by_name[short].append(i)
    for idxs in by_name.values():
        if len(idxs) < 2 or len(idxs) > NEAR_MAX_BUCKET:
            continue
        seqs = {i: deep_seq(fns[i]) for i in idxs}
        for i in idxs:
            if i in group_of:
                continue
            for j in idxs:
                if j == i or (j not in group_of and j < i):
                    continue
                matcher = difflib.SequenceMatcher(a=seqs[i], b=seqs[j], autojunk=False)
                if matcher.quick_ratio() < NEAR_RATIO or matcher.ratio() < NEAR_RATIO:
                    continue
                near = Member(**{**asdict(fns[i].member), "name": "~" + fns[i].member.name})
                if j in group_of:
                    group = groups[group_of[j]]
                    group.members.append(near)
                    if group.saved:  # a low-confidence ("fields") group stays at zero
                        group.saved += fns[i].member.lines - 1
                else:
                    groups.append(
                        Group(
                            kind="M",
                            tier="near",
                            label="near-identical sibling methods",
                            members=[fns[j].member, near],
                            saved=min(fns[i].member.lines, fns[j].member.lines) - 2,
                            fix="share the common part; the differing call becomes a hook or a parameter",
                            public=fns[i].member.public or fns[j].member.public,
                        )
                    )
                    group_of[j] = len(groups) - 1
                group_of[i] = group_of[j]
                break


# --------------------------------------------------------------------------- classes


@dataclass(frozen=True, kw_only=True, slots=True)
class ClassShape:
    """A class's annotated fields, in order."""

    member: Member
    names: tuple[str, ...]
    annotations: tuple[str, ...]
    decls: tuple[tuple[str, int, int], ...]  # (unparsed declaration, line, span)
    configs: tuple[tuple[str, int], ...]
    bases: tuple[str, ...]


def collect_classes(path: Path, tree: ast.Module, public_file: bool) -> list[ClassShape]:
    """Every class with its annotated fields, Field declarations and model_config."""
    shapes: list[ClassShape] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        names: list[str] = []
        anns: list[str] = []
        decls: list[tuple[str, int, int]] = []
        configs: list[tuple[str, int]] = []
        for stmt in node.body:
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                if stmt.target.id.isupper() or stmt.target.id.startswith("__"):
                    continue
                if "ClassVar" in ast.unparse(stmt.annotation):
                    continue
                names.append(stmt.target.id)
                anns.append(ast.unparse(stmt.annotation))
                if isinstance(stmt.value, ast.Call):
                    decls.append((ast.unparse(stmt), stmt.lineno, span(stmt)))
            elif isinstance(stmt, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "model_config" for t in stmt.targets
            ):
                configs.append((ast.unparse(stmt.value), stmt.lineno))
        shapes.append(
            ClassShape(
                member=Member(
                    path=str(path),
                    line=node.lineno,
                    end=node.end_lineno or node.lineno,
                    name=node.name,
                    lines=span(node),
                    public=public_file,
                ),
                names=tuple(names),
                annotations=tuple(anns),
                decls=tuple(decls),
                configs=tuple(configs),
                bases=tuple(ast.unparse(b) for b in node.bases),
            )
        )
    return shapes


def layer(path: str) -> str:
    """Which layer a file belongs to: a field copy between layers is often deliberate."""
    parts = path.split("/")
    if "db" in parts and "models" in parts:
        return "orm"
    for name in ("db", "api"):
        if name in parts[1:]:
            return name
    return parts[0] if len(parts) > 1 else path


def replace_word(text: str, word: str) -> str:
    """Replace one entity word (snake or Camel, singular or plural) in an identifier with X."""
    cap = word.capitalize()
    text = re.sub(rf"(?<![a-z]){word}s?(?![a-z])", "X", text)
    return re.sub(rf"{cap}s?(?![a-z])", "X", text)


def group_families(shapes: list[ClassShape]) -> list[Group]:
    """Parallel families (F) and generic candidates (G)."""
    groups: list[Group] = []
    # F: one entity word swapped across names and annotations.
    buckets: dict[tuple[tuple[str, ...], tuple[str, ...]], dict[str, ClassShape]] = defaultdict(dict)
    for shape in shapes:
        if len(shape.names) < MIN_FIELDS:
            continue
        stems = {w for n in shape.names for w in words(n)} - GENERIC_WORDS
        stems |= {w for w in words(shape.member.name)} - GENERIC_WORDS
        for stem in stems:
            if len(stem) < 3:
                continue
            new_names = tuple(replace_word(n, stem) for n in shape.names)
            if sum("X" in n for n in new_names) < 2:
                continue
            key = (new_names, tuple(replace_word(a, stem) for a in shape.annotations))
            buckets[key][f"{shape.member.path}:{shape.member.line}"] = shape
    seen: set[frozenset[str]] = set()
    for (names, _), members in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
        if len(members) < 2:
            continue
        ids = frozenset(members)
        if ids in seen or any(ids < s for s in seen):
            continue
        if len({m.names for m in members.values()}) < 2:
            continue  # same names everywhere: not a stem family (exact twins are caught below)
        seen.add(ids)
        ms = list(members.values())
        public = any(m.member.public for m in ms)
        n = len(ms)
        groups.append(
            Group(
                kind="F",
                tier="stem",
                label="parallel class family",
                members=[m.member for m in ms],
                saved=0 if public else (n - 1) * len(names),
                fix=(
                    "public: keep the classes (JSON names, key order); share behaviour via a Protocol + "
                    "Generic function"
                    if public
                    else "internal: one Generic[T] record keyed by a role (e.g. EntityOrderCount) or a base"
                ),
                public=public,
                note=f"fields={','.join(names)}",
            )
        )
    # G: same names, annotations differ only in class names.
    gb: dict[tuple[tuple[str, ...], tuple[str, ...]], list[ClassShape]] = defaultdict(list)
    for shape in shapes:
        if len(shape.names) < 2:
            continue
        skeleton = tuple(re.sub(r"\b[A-Z][A-Za-z0-9]*[a-z][A-Za-z0-9]*\b", "T", a) for a in shape.annotations)
        gb[(shape.names, skeleton)].append(shape)
    for (names, _), ms in gb.items():
        if len(ms) < 2:
            continue
        layers = {layer(m.member.path) for m in ms}
        if len({m.annotations for m in ms}) < 2:
            # Identical fields under different class names: a twin record.
            if len({m.member.name for m in ms}) < 2 or len(names) < MIN_FIELDS:
                continue
            tier, fix = "twin", "one record (or an alias); twins drift"
        else:
            tier, fix = "generic", "a Generic[T] model / dataclass parametrised by the differing type"
        public = any(m.member.public for m in ms)
        cross = len(layers) > 1
        if cross:
            fix = "layer copies (" + "+".join(sorted(layers)) + "): leave, or build one from the other in from_*"
        groups.append(
            Group(
                kind="G",
                tier=("layers" if cross else tier),
                label="same fields",
                members=[m.member for m in ms],
                saved=0 if cross else (len(ms) - 1) * len(names),
                fix=fix + ("; public: Generic[T] keeps names and order only if the field order matches" if public else ""),
                public=public,
                note=f"fields={','.join(names)}",
            )
        )
    return groups


def group_declarations(shapes: list[ClassShape]) -> list[Group]:
    """D: the same Field(...) declaration, or the same model_config, in three or more classes."""
    groups: list[Group] = []
    decl_sites: dict[str, list[tuple[ClassShape, int, int]]] = defaultdict(list)
    cfg_sites: dict[str, list[tuple[ClassShape, int]]] = defaultdict(list)
    for shape in shapes:
        for text, line, lines in shape.decls:
            decl_sites[text].append((shape, line, lines))
        for text, line in shape.configs:
            cfg_sites[text].append((shape, line))
    for text, sites in decl_sites.items():
        if len(sites) < MIN_DECL_COPIES or len({s.member.path for s, _, _ in sites}) < 2:
            continue
        lines = sites[0][2]
        groups.append(
            Group(
                kind="D",
                tier="field",
                label="same Field declaration",
                members=[
                    Member(
                        path=s.member.path,
                        line=line,
                        end=line + lines - 1,
                        name=s.member.name,
                        lines=lines,
                        public=s.member.public,
                    )
                    for s, line, _ in sites
                ],
                saved=(len(sites) - 1) * (lines - 1) if lines > 1 else 0,
                fix="an Annotated[...] alias (schema unchanged); a mixin only if the field order may move",
                public=any(s.member.public for s, _, _ in sites),
                note=text[:110].replace("\n", " "),
            )
        )
    for text, sites in cfg_sites.items():
        if len(sites) < MIN_DECL_COPIES:
            continue
        groups.append(
            Group(
                kind="D",
                tier="config",
                label="same model_config",
                members=[
                    Member(path=s.member.path, line=line, end=line, name=s.member.name, lines=1, public=s.member.public)
                    for s, line in sites
                ],
                saved=0,  # one line each: a base buys consistency, not lines
                fix="a config base (no fields, so key order is unchanged) or a shared ConfigDict constant",
                public=any(s.member.public for s, _ in sites),
                note=text[:110],
            )
        )
    return groups


# --------------------------------------------------------------------------- route windows


def handler_blocks(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> Iterator[list[ast.AST]]:
    """Every run of WINDOW statements in any statement list of a handler, plus each except block."""
    for node in ast.walk(fn):
        if isinstance(node, ast.ExceptHandler):
            yield [node]  # an except block is one unit
            continue
        for name in ("body", "orelse", "finalbody"):
            stmts = getattr(node, name, None)
            if not isinstance(stmts, list) or not stmts or not isinstance(stmts[0], ast.stmt):
                continue
            stmts = without_docstring(stmts) if node is fn else stmts
            for start in range(max(len(stmts) - WINDOW + 1, 0)):
                yield stmts[start : start + WINDOW]


def group_route_windows(trees: list[tuple[Path, ast.Module]]) -> list[Group]:
    """R: three-statement windows, names and literals blanked, repeated in 3+ route files."""
    buckets: dict[str, dict[str, Member]] = defaultdict(dict)
    for path, tree in trees:
        if "route" not in path.name:
            continue
        for node in tree.body:
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) or not is_route(node):
                continue
            for window in handler_blocks(node):
                lines = sum(span(s) for s in window)
                if lines < MIN_WINDOW_LINES:
                    continue
                toks: list[Token] = []
                for s in window:
                    toks.extend(tokens(s))
                key = fingerprint(toks, "norm")
                buckets[key].setdefault(
                    f"{path}:{node.lineno}",
                    Member(
                        path=str(path),
                        line=getattr(window[0], "lineno"),
                        end=getattr(window[-1], "end_lineno"),
                        name=node.name,
                        lines=lines,
                        public=True,
                    ),
                )
    groups: list[Group] = []
    for members in buckets.values():
        if len({m.path for m in members.values()}) < MIN_WINDOW_FILES:
            continue
        ms = sorted(members.values(), key=lambda m: (m.path, m.line))
        avg = sum(m.lines for m in ms) // len(ms)
        groups.append(
            Group(
                kind="R",
                tier="window",
                label="route-handler block",
                members=ms,
                saved=(len(ms) - 1) * (avg - 1),
                fix="a shared dependency (Depends) or helper; handler signatures unchanged",
                public=False,
            )
        )
    return groups


# --------------------------------------------------------------------------- main


def package(path: str) -> str:
    """The first path component: packages that ship separately cannot share code."""
    return path.split("/", 1)[0]


def split_by_package(group: Group) -> None:
    """Recount a group that spans two packages: only copies within one package can go."""
    by_pkg: dict[str, list[Member]] = defaultdict(list)
    for m in group.members:
        by_pkg[package(m.path)].append(m)
    if len(by_pkg) < 2 or group.saved == 0:
        return
    total = len(group.members)
    within = sum(len(ms) - 1 for ms in by_pkg.values())
    group.saved = group.saved * within // max(total - 1, 1)
    group.note = (group.note + "; " if group.note else "") + "spans packages: only same-package copies can merge"


def scan(roots: list[str], public_re: re.Pattern[str] = re.compile(DEFAULT_PUBLIC)) -> list[Group]:
    """Run every kind over the roots."""
    fns: list[Fn] = []
    shapes: list[ClassShape] = []
    trees: list[tuple[Path, ast.Module]] = []
    for path in python_files(roots):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        public_file = bool(public_re.search(path.as_posix()))
        trees.append((path, tree))
        fns.extend(collect_functions(path, tree, public_file))
        shapes.extend(collect_classes(path, tree, public_file))
    groups = group_functions(fns) + group_families(shapes) + group_declarations(shapes)
    groups += group_route_windows(trees)
    for g in groups:
        split_by_package(g)
    return sorted(groups, key=lambda g: (-g.saved, -len(g.members)))


def main() -> int:
    """Print groups ranked by the lines a fix would remove."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("roots", nargs="+")
    parser.add_argument("--top", type=int, default=40)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--public", default=DEFAULT_PUBLIC, help="regex: paths whose classes are public")
    args = parser.parse_args()
    groups = scan(args.roots, re.compile(args.public))
    counts: dict[str, int] = defaultdict(int)
    saved: dict[str, int] = defaultdict(int)
    for g in groups:
        k = f"{g.kind}:{g.tier}"
        counts[k] += 1
        saved[k] += g.saved
    print("== counts (kind:tier  groups  est. lines that would go)")
    for k in sorted(counts):
        print(f"   {k:<22} {counts[k]:>5} {saved[k]:>7}")
    print(f"   {'TOTAL':<22} {len(groups):>5} {sum(saved.values()):>7}")
    for i, g in enumerate(groups[: args.top], 1):
        pub = " PUBLIC" if g.public else ""
        print(f"\n#{i} [{g.kind}:{g.tier}] {g.label} x{len(g.members)} ~{g.saved} lines{pub}")
        print(f"   fix: {g.fix}")
        if g.note:
            print(f"   note: {g.note}")
        if g.extra:
            print(f"   diff: {g.extra}")
        for m in g.members:
            print(f"   {m.path}:{m.line} {m.name} ({m.lines} lines)")
    if args.json:
        args.json.write_text(json.dumps([asdict(g) for g in groups], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
