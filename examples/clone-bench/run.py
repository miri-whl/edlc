#!/usr/bin/env python3
"""Run each clone detector in bench.toml on cases/, score it, and write results/cases/.

Usage::

    python run.py                       # every tool
    python run.py --tool jscpd-renamed  # one tool (repeat --tool for more)
    python run.py --no-fetch            # skip tools whose launcher downloads the tool
    python run.py --list                # list the tools and what each needs

Python 3.11 or newer, standard library only. Nothing is installed by this script. A tool whose
launcher (``npx``, ``uvx``, ``pmd``) is not on PATH is skipped, and the summary says why. Two
launchers fetch a pinned package into their own cache on first use (``npx -y``, ``uvx``); the
driver says so before it runs one, and ``--no-fetch`` skips those tools instead.

Scoring rule: a copy counts as found when ONE report covers at least half of its lines and also
touches another copy in the same group. A union over many reports is not allowed: a tool that
reports thousands of overlapping small windows would otherwise "find" a whole method that none
of its reports shows.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import time
import tomllib
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("run.py needs Python 3.11 or newer (it reads bench.toml with tomllib).")

ROOT = Path(__file__).resolve().parent
Span = tuple[str, int, int]  # file (relative to the bench root), first line, last line


@dataclass(kw_only=True)
class Outcome:
    """What happened when one tool ran."""

    status: str  # ran, skipped, failed
    reason: str = ""
    exit_code: int | None = None
    seconds: float | None = None
    version: str = ""
    reports: int | None = None
    found: dict[str, int] = field(default_factory=dict)

    def as_json(self) -> dict[str, object]:
        out: dict[str, object] = {"status": self.status}
        for key in ("reason", "exit_code", "seconds", "version", "reports"):
            value = getattr(self, key)
            if value not in ("", None):
                out[key] = value
        if self.found:
            out["found"] = self.found
            out["total"] = sum(self.found.values())
        return out


# --------------------------------------------------------------------------- reading tool output


def rel(path: str) -> str:
    """Normalise a reported path to ``cases/<file>``, whatever the tool printed."""
    path = path.replace("\\", "/")
    match = re.search(r"(?:^|/)(cases/.+)$", path)
    if match:
        return match.group(1)
    path = re.sub(r"^(\./)+", "", path)
    if not (ROOT / path).exists() and (ROOT / "cases" / path).exists():
        return f"cases/{path}"  # some tools print paths relative to the directory they scanned
    return path


def parse_jscpd(text: str) -> list[list[Span]]:
    data = json.loads(text)
    return [
        [(rel(f["name"]), f["start"], f["end"]) for f in (d["firstFile"], d["secondFile"])]
        for d in data["duplicates"]
    ]


def parse_pdh(text: str) -> list[list[Span]]:
    data = json.loads(text)
    return [[(rel(u["file"]), u["start"], u["end"]) for u in (c["unit_a"], c["unit_b"])] for c in data["clones"]]


def parse_pychase(text: str) -> list[list[Span]]:
    data = json.loads(text[text.index("{") :])
    return [
        [(rel(s["file"]), s["start_line"], s["end_line"]) for s in (c["left"], c["right"])]
        for c in data["candidates"]
    ]


def parse_clonedigger(text: str) -> list[list[Span]]:
    data = json.loads(text[text.index("[") :])
    return [[(rel(s["path"]), s["start"], s["end"]) for s in (c["first"], c["second"])] for c in data]


def parse_cpd_xml(text: str) -> list[list[Span]]:
    root = ET.fromstring(text)
    ns = {"c": root.tag[1 : root.tag.index("}")]} if root.tag.startswith("{") else {"c": ""}
    out = []
    for dup in root.findall("c:duplication", ns):
        out.append(
            [(rel(f.get("path", "")), int(f.get("line", "0")), int(f.get("endline", "0"))) for f in dup.findall("c:file", ns)]
        )
    return out


SYMILAR_FILE = re.compile(r"^==(.+?):\[(\d+):(\d+)\]\s*$")


def parse_symilar(text: str) -> list[list[Span]]:
    """``==path:[start:end]`` lines, one block per report; start is 0-based, end is exclusive."""
    out: list[list[Span]] = []
    current: list[Span] = []
    for line in text.splitlines():
        match = SYMILAR_FILE.match(line)
        if match:
            current.append((rel(match.group(1)), int(match.group(2)) + 1, int(match.group(3))))
            continue
        if current:
            out.append(current)
            current = []
    if current:
        out.append(current)
    return out


def parse_scanner(text: str) -> list[list[Span]]:
    groups = json.loads(text)
    return [[(rel(m["path"]), m["line"], m["end"]) for m in g["members"]] for g in groups]


PARSERS = {
    "jscpd": parse_jscpd,
    "pdh": parse_pdh,
    "pychase": parse_pychase,
    "clonedigger": parse_clonedigger,
    "cpd-xml": parse_cpd_xml,
    "symilar": parse_symilar,
    "scanner": parse_scanner,
}


# --------------------------------------------------------------------------- scoring


def overlaps(member: Span, frag: Span) -> bool:
    return member[0] == frag[0] and not (frag[2] < member[1] or frag[1] > member[2])


def score(groups: list[dict], reports: list[list[Span]]) -> dict[str, int]:
    """Members found per group, under the single-report rule."""
    result: dict[str, int] = {}
    for group in groups:
        members: list[Span] = [(m["file"], m["start"], m["end"]) for m in group["member"]]
        found: set[int] = set()
        for report in reports:
            hit = {i for i, m in enumerate(members) for f in report if overlaps(m, f)}
            if len(hit) < 2:
                continue
            for i in hit:
                m = members[i]
                covered: set[int] = set()
                for f in report:
                    if overlaps(m, f):
                        covered |= set(range(max(f[1], m[1]), min(f[2], m[2]) + 1))
                if len(covered) * 2 >= m[2] - m[1] + 1:
                    found.add(i)
        result[group["id"]] = len(found)
    return result


# --------------------------------------------------------------------------- running


def expand(command: str, out_dir: Path, case_files: list[str]) -> list[str]:
    args: list[str] = []
    for token in shlex.split(command):
        if token == "{files}":
            args.extend(case_files)
            continue
        args.append(
            token.replace("{cases}", "cases")
            .replace("{out}", out_dir.relative_to(ROOT).as_posix())
            .replace("{python}", sys.executable)
        )
    return args


def scrub(out_dir: Path) -> None:
    """Make every path in the raw output relative: tool output often holds absolute paths."""
    home = str(Path.home())
    for path in out_dir.rglob("*"):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        clean = text.replace(str(ROOT) + "/", "").replace(str(ROOT), ".").replace(home, "~")
        if clean != text:
            path.write_text(clean, encoding="utf-8")


def tool_version(tool: dict) -> str:
    cmd = tool.get("version_command")
    if not cmd:
        return ""
    try:
        proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=120, cwd=ROOT)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    match = re.search(r"\d+\.\d+(?:\.\d+)*", proc.stdout + proc.stderr)  # PMD prints a banner first
    return match.group(0) if match else ""


def run_tool(tool: dict, groups: list[dict], case_files: list[str], allow_fetch: bool, out_root: Path) -> Outcome:
    name = tool["name"]
    missing = [exe for exe in tool.get("needs", []) if shutil.which(exe) is None]
    if missing:
        return Outcome(status="skipped", reason=f"not on PATH: {', '.join(missing)} (this script installs nothing)")
    if tool.get("fetches") and not allow_fetch:
        return Outcome(status="skipped", reason=f"--no-fetch: the command would download {tool['fetches']}")
    if tool.get("fetches"):
        print(f"  note: this command downloads {tool['fetches']} if it is not cached yet")
    out_dir = out_root / name
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    args = expand(tool["command"], out_dir, case_files)
    print(f"  $ {shlex.join(a if not a.startswith(str(ROOT)) else a.replace(str(ROOT), '.') for a in args)}")
    start = time.perf_counter()
    try:
        proc = subprocess.run(args, capture_output=True, text=True, cwd=ROOT, timeout=tool.get("timeout", 1800))
    except subprocess.TimeoutExpired:
        return Outcome(status="failed", reason="timed out")
    except OSError as e:
        return Outcome(status="failed", reason=f"could not start: {e}")
    seconds = round(time.perf_counter() - start, 1)
    (out_dir / "stdout.txt").write_text(proc.stdout, encoding="utf-8")
    (out_dir / "stderr.txt").write_text(proc.stderr, encoding="utf-8")
    output = tool.get("output", "stdout")
    source = out_dir / "stdout.txt" if output == "stdout" else ROOT / output.replace("{out}", out_dir.relative_to(ROOT).as_posix())
    outcome = Outcome(status="ran", exit_code=proc.returncode, seconds=seconds, version=tool_version(tool))
    if not source.exists():
        scrub(out_dir)
        return Outcome(status="failed", exit_code=proc.returncode, seconds=seconds,
                       reason=f"no output at {source.relative_to(ROOT)}; see {out_dir.relative_to(ROOT)}/stderr.txt")
    try:
        reports = PARSERS[tool["format"]](source.read_text(encoding="utf-8"))
    except (ValueError, KeyError, ET.ParseError) as e:
        scrub(out_dir)
        return Outcome(status="failed", exit_code=proc.returncode, seconds=seconds,
                       reason=f"could not read {source.name}: {e}")
    (out_dir / "reports.json").write_text(json.dumps(reports), encoding="utf-8")
    scrub(out_dir)
    outcome.reports = len(reports)
    outcome.found = score(groups, reports)
    return outcome


# --------------------------------------------------------------------------- main


def comparison(bench: dict, summary: dict, original: dict) -> str:
    gids = [g["id"] for g in bench["group"]]
    sizes = {g["id"]: len(g["member"]) for g in bench["group"]}
    head = "| Tool | " + " | ".join(f"{g} ({sizes[g]})" for g in gids) + " | Total (30) | Original test set | Original full tree |"
    lines = [head, "|" + "---|" * (len(gids) + 4)]
    for name, result in summary["tools"].items():
        orig_test = original.get("test_set", {}).get(name, {})
        orig_full = original.get("full_tree", {}).get(name, {})

        def fmt(d: dict) -> str:
            return f"{sum(d[g] for g in gids)} ({' / '.join(str(d[g]) for g in gids)})" if d else "n/a"

        if result.get("status") != "ran":
            cells = ["–"] * len(gids) + [result.get("status", "")]
        else:
            cells = [str(result["found"][g]) for g in gids] + [str(result["total"])]
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {fmt(orig_test)} | {fmt(orig_full)} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tool", action="append", help="run only this tool (repeatable)")
    parser.add_argument("--no-fetch", action="store_true", help="skip tools whose launcher downloads them")
    parser.add_argument("--list", action="store_true", help="list the tools and exit")
    args = parser.parse_args()

    bench = tomllib.loads((ROOT / "bench.toml").read_text(encoding="utf-8"))
    tools = bench["tool"]
    if args.list:
        for t in tools:
            print(f"{t['name']:<16} {t['version']:<10} needs {', '.join(t.get('needs', [])) or '-'}"
                  + (f"; downloads {t['fetches']}" if t.get("fetches") else ""))
        return 0
    known = {t["name"] for t in tools}
    unknown = sorted(set(args.tool or []) - known)
    if unknown:
        parser.error(f"unknown tool(s): {', '.join(unknown)}; known: {', '.join(sorted(known))}")
    chosen = [t for t in tools if not args.tool or t["name"] in args.tool]

    case_files = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "cases").rglob("*.py"))
    out_root = ROOT / "results" / "cases"
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = out_root / "summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    summary.setdefault("tools", {})
    summary["rule"] = bench["bench"]["rule"]
    summary["groups"] = {g["id"]: len(g["member"]) for g in bench["group"]}

    for tool in chosen:
        print(f"{tool['name']} ({tool['version']})")
        outcome = run_tool(tool, bench["group"], case_files, not args.no_fetch, out_root)
        if outcome.status == "ran":
            print(f"  found {sum(outcome.found.values())} of 30: {outcome.found}  ({outcome.reports} reports, {outcome.seconds} s)")
        else:
            print(f"  {outcome.status}: {outcome.reason}")
        summary["tools"][tool["name"]] = outcome.as_json()

    order = [t["name"] for t in tools]
    summary["tools"] = {k: summary["tools"][k] for k in order if k in summary["tools"]}
    summary_path.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")

    original_path = ROOT / "results" / "original" / "recall.json"
    original = json.loads(original_path.read_text()) if original_path.exists() else {}
    print("\n" + comparison(bench, summary, original))
    print(f"\nWrote {summary_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
