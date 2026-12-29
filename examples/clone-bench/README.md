# clone-bench: do clone detectors find renamed copies?

*Measured 2026-12-29. Tag: runs (the recall test below runs from this directory) and a published
result on private code (`results/original/`), which you can read but not rerun.*

A method gets copied into a sibling class and its nouns renamed: `customer_id=c.customer_id`
becomes `product_id=p.product_id`. Copy-and-adapt edits, by people or by coding agents, leave this
shape behind. A duplicate check that compares lines or tokens as written passes it, because no two
lines match. This bench asks one
question of eight clone detectors: **does it find copies whose names differ?**

The full write-up is [Testing eight clone detectors](https://miri-whl.github.io/edlc/lessons/commonality/detector-test/)
on the EDLC site. The lesson that uses it is [Commonality](https://miri-whl.github.io/edlc/lessons/commonality/).

It holds 30 known copies in four groups, written as a made-up shop. The tools run as commands,
each is scored by the same rule, and the result goes to `results/cases/summary.json`.

## The cases

| Group | Kind | What | Copies | Files |
|---|---|---|---|---|
| G1 | renamed | The same `from_result` constructor on four response models; the fourth copy wraps one value in an extra call | 4 | 1 |
| G2 | renamed | The same `delete` method in three repositories | 3 | 3 |
| G3 | identical | The same case-insensitive enum lookup (`_missing_`) on eleven enums; seven have a 9-line docstring, four a 1-line one | 11 | 4 |
| G4 | block | The same six-line `except` block (repository error to HTTP 500) in twelve route handlers | 12 | 2 |

`bench.toml` lists every copy with its file and first and last line.

The cases were made from real code that can't be published. The names, strings, comments and
docstrings were rewritten for the made-up shop. Stock phrases that say nothing about the original
("Whether to commit the transaction") and general names (`update`, `is_urgent`) stayed. What the
detectors react to was kept:

- the structure, and each copy's line count;
- which tokens are equal and which differ between copies (checked token by token for each pair of
  copies);
- the extra call in G1's fourth copy, and G3's docstrings of different lengths.

The originals held more surrounding code: about 4,300 lines in ten files, against 2,130 here.
Some of that context was dropped (other methods of the same classes, one enum, module headers).

## Running it

```
cd examples/clone-bench             # from the root of the repository
python run.py                       # every tool (Python 3.11 or newer, standard library only)
python run.py --tool jscpd-renamed  # one tool; repeat --tool for more
python run.py --no-fetch            # skip the tools whose launcher downloads them
python run.py --list                # each tool and what it needs
```

`run.py` installs nothing. A tool whose launcher is not on `PATH` is skipped, and the summary says
why. What each tool needs:

| Tool | Version | Needs on PATH | Downloads on first run |
|---|---|---|---|
| jscpd-renamed, jscpd-default | 5.5.0 | `npx` (Node.js) | `jscpd@5.5.0` into the npx cache |
| scanner | prototype (`scanner.py`) | Python | nothing |
| clonedigger | revival, commit `db4aa59` | `uvx`, `git` | the tool from GitHub; Python 3.12 if uv has none |
| pdh (pyDoppelgangerHunt) | 1.0.0, commit `b9966dd` | `uvx`, `git` | the same |
| pychase | 0.1.0, commit `aa2548e` | `uvx`, `git` | the same |
| pmd-cpd | 7.31.0 | `pmd` (and Java) | nothing; install PMD yourself |
| symilar | pylint 3.3.9 | `uvx` | `pylint==3.3.9` from PyPI |

Commands and flags are in `bench.toml`. Each tool runs from this directory. Its raw output, with
absolute paths made relative, goes to `results/cases/<tool>/`, together with `reports.json` (the
reports as `[file, first line, last line]` fragments) and its scores in `results/cases/summary.json`.
A non-zero exit code is recorded but is not a failure: several of these tools exit 1 when they
find clones.

### The scoring rule

A copy counts as **found** when **one** report covers at least half of its lines and also
touches another copy in the same group. Two looser rules were tried on the original code and
dropped because they rewarded noise. With "any overlap", a line matcher "found" G1 through four
identical docstring lines. With "the union of all reports", a tool that reports thousands of
overlapping four-line windows "found" whole methods that none of its reports covers.

## Results

On the cases (this directory), next to the original run on private code:

| Tool | G1 (4) | G2 (3) | G3 (11) | G4 (12) | Cases (30) | Original test set | Original full tree |
|---|---|---|---|---|---|---|---|
| jscpd-renamed | 4 | 3 | 11 | 12 | **30** | 30 | 30 |
| clonedigger | 4 | 3 | 11 | 12 | **30** | 30 | 30 |
| pychase | 4 | 3 | 11 | 8 | 26 | 26 | 26 |
| scanner | 4 | 3 | 11 | 0 | 18 | 18 | 30 |
| pdh | 4 | 3 | **0** | 8 | 15 | 26 | 26 |
| pmd-cpd | 0 | 0 | 4 | 10 | 14 | 14 | 14 |
| symilar | 0 | 0 | 4 | 10 | 14 | 14 | 11 |
| jscpd-default | 0 | 0 | 8 | 0 | 8 | 8 | 8 |
| line-based check | – | – | – | – | not published | 16 | 16 |

"Original test set" is the ten private files the cases stand in for. "Original full tree" is the
whole private codebase (about 465,000 lines). Per-group numbers for both are in
`results/original/recall.json`.

**The pattern:** every tool that blanks or abstracts identifiers finds G1 and G2. No tool that
compares names as written does: PMD CPD, `symilar`, the line-based check, and jscpd without its
flags. The difference is the renaming, not the algorithm. jscpd goes from 8 to 30 with two flags,
`--ignore-identifiers --ignore-literals`. PMD CPD accepts the same flags for Python but ignores
them.

### Where the cases differ from the original, and why

Seven of the eight tools give the same count per group on the cases as on the original test set.
pdh is the exception, and the scanner differs from the full tree:

- **pdh finds 0 of 11 in G3 here, 11 of 11 on the original.** pdh discards "ubiquitous shingles":
  code shapes that appear in more than a set share of all units (`--max-index-frequency`, default
  0.25). The cases are a small corpus, and the eleven identical lookups cross that share. In the
  larger original files they didn't. Evidence: on the G3 files alone, pdh pairs every copy (55
  pairs). With the cap lifted (`--max-index-frequency 1`) it scores 4 / 3 / 11 / 8 on the cases,
  the original numbers. The bench keeps the original settings, so the table shows the drop. The
  lesson for users: pdh's results depend on what else is in the corpus.
- **The scanner finds 0 of 12 in G4 here, and on the original test set, but 12 of 12 on the full
  tree.** Its route-block rule needs the same block in three or more route files. The cases and
  the test set have it in two; the full tree has it in many more. This is the scanner's design.

`symilar` gives 14 on both the cases and the test set, but 11 on the full tree (G4 7 instead of
10). That gap is between the two original runs, not the cases, and it was not investigated.

## What this bench can't show

- **Whether a report is worth acting on.** Recall says a tool sees the copies; it says nothing
  about the other reports a person must read. On the private full tree, only 10 of 90 randomly
  sampled reports (10 per tool) were judged worth merging. The tools' largest reports did much
  better: pdh 10 of 10, jscpd-renamed 6 of 10. Those verdicts are in `results/judged.csv` and
  `results/original/precision.json`, as totals and verdicts only, because the judged code is
  private.
- **Volume and speed on real code.** `results/original/full_tree_volume.json` gives reports,
  fragments, clusters, lines flagged and seconds on the full tree. These are full-tree results
  that readers can't reproduce, because that code is private. Timings on the cases (under a second
  each) say nothing about scale: on the full tree, symilar took 424 s and pdh 126 s.
- **More than one codebase.** All of this comes from one Python service and its client library,
  written mostly in one style (FastAPI, Pydantic, SQLAlchemy).
- **Statistical confidence.** Four groups, 30 copies, and 10 judged reports per tool per sample,
  each judged once.
- **Public shape.** None of these tools knows that, in a Pydantic codebase, a base class that
  declares fields reorders the JSON keys and the OpenAPI schema. Whether to merge, and in what
  shape, is still a person's call.

## Files

```
README.md        this file
bench.toml       the tools (exact commands, versions) and the 30 copies
run.py           the driver: runs each tool, scores it, writes results/cases/
scanner.py       our own prototype scanner (AST fingerprints, graded by how copies differ)
cases/           the 30 copies, as Python files named by group (g1_..., g4_...)
results/
  cases/         raw output of each tool on cases/, plus summary.json
  original/      the published results on private code, totals only
  judged.csv     one row per judged report: tool, sample, verdict, line counts
```

`judged.csv` columns: `tool`, `sample` (`random-10`, `top-10-by-size`, or `own-ranking-top-10`,
the scanner's own top 10 by estimated lines saved), `verdict` (`MERGE`, `WEAK`, `NO`), `lines_a`
and `lines_b` (the two fragments' line counts), and `fragments_in_report`.

## Tools tried and left out

- **NiCad 7.0** built and ran, but its Python grammar failed to parse 9 of the 10 original files.
  It predates annotated assignments (`total: int = Field(...)`).
- **Dolos 2.10** scores pairs of files, not methods, so copies inside one file are invisible to it.
- **The line-based check** is an in-house duplicate finder that hashes identical lines. Its results
  are in `results/original/`; its code is not part of this bench.

## Notes

- The scanner's JSON gives each site's last line (`end`), which the driver uses for scoring. In the
  original run, route handlers grouped as whole functions were scored up to the last *body* line
  counted from the `def`, a shorter span. That affected 14 of 758 full-tree groups and none of the
  30 copies.
- Clone Digger is GPL-3.0. This bench calls it as a command and copies none of its code.

## Sources

- Baker, *On finding duplication and near-duplication in large software systems*, WCRE 1995.
- Roy, Cordy, Koschke, *Comparison and evaluation of code clone detection techniques and tools: a
  qualitative approach*, Science of Computer Programming 74(7), 2009.
- Juergens, Deissenboeck, Hummel, Wagner, *Do code clones matter?*, ICSE 2009.
- jscpd: https://github.com/kucherenko/jscpd
- pyDoppelgangerHunt: https://github.com/jonathanschaab/pyDoppelgangerHunt
- Clone Digger, revived: https://github.com/mathbeal/clonedigger-revival
- PyChase: https://github.com/Rudra644/PyChase
- PMD CPD: https://pmd.github.io/
- pylint `symilar`: https://github.com/pylint-dev/pylint
