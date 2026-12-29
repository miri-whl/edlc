---
title: Testing eight clone detectors
description: How eight clone detectors did on one Python codebase of 465,000 lines: which copies each one found, how much it reported and how many reports were worth merging. Includes a small public version that you can run.
---

# Testing eight clone detectors

This is the test behind the [Commonality](../index.html) lesson. We wanted a tool that finds a method after someone copies it into another class and renames the nouns. We ran eight detectors on one codebase and measured what each one found, how much it reported and whether the reports were worth acting on.

{% call status() %}
{{ tag("runs") }} Everything was measured on December 29, 2026, on one Python service and its client library: 2,313 files and about 465,000 lines. The code is private. A [public version](https://github.com/miri-whl/edlc/tree/main/examples/clone-bench) of the first measurement is in our repository. See [Run it yourself](#run-it-yourself).
{% endcall %}

## The short answer

- **Best detector: jscpd 5.5, with two flags.** It found all 30 known copies in under a second. Its reports are many and come in no useful order.
- **Best reports: pyDoppelgangerHunt.** All ten of its largest reports were worth merging. It took two minutes and missed four copies.
- **Our own scanner** found all 30 as well. Its detection added little to jscpd. Its ranking was worth keeping, because it knows what differs between two copies and which modules are public.

## How we tested

We took four measurements, and each answers a different question.

{% call table("Measurement", "The question", "How") %}
Recall | Does it find the copies we know about? | 30 copies in four groups, checked in the source
Volume | How much would a person have to read? | The reports, places and lines each tool flags
Precision | Are the reports worth merging? | Reviewer agents judged samples without seeing the tool's name
Overlap | Do the tools find different things? | Each copy judged worth merging, looked up in every tool's output
{% endcall %}

The four groups cover different kinds of copy:

{% call table("Group", "What was copied", "Copies", "Type") %}
G1 | A constructor in four response classes, in one file | 4 | 2, and one copy with an extra call is type 3
G2 | A `delete` method in three repositories, in three files | 3 | 2
G3 | The same case-insensitive lookup in eleven enums | 11 | 1, with docstrings of different lengths
G4 | The same `except` block in twelve route handlers | 12 | 1 or 2, inside a longer function
{% endcall %}

A copy counts as found when **one** report covers at least half of its lines and also touches another copy in its group. We tried two looser rules and dropped both, because they rewarded noise:

- **Any overlap.** A line matcher "found" G1 through four identical docstring lines.
- **All reports added together.** A tool that reports thousands of small overlapping windows "found" whole methods that none of its reports showed.

Each tool ran with its default settings, and with the setting it documents for renamed code. When a tool missed a group, we tried its other options and kept the best run.

## Recall: which copies each tool found

{% call table("Detector", "G1, renamed", "G2, renamed", "G3, identical", "G4, block", "All 30") %}
jscpd, told to ignore names | 4 of 4 | 3 of 3 | 11 of 11 | 12 of 12 | **30**
Clone Digger, at distance 20 | 4 of 4 | 3 of 3 | 11 of 11 | 12 of 12 | **30**
Our scanner | 4 of 4 | 3 of 3 | 11 of 11 | 12 of 12 | **30**
pyDoppelgangerHunt | 4 of 4 | 3 of 3 | 11 of 11 | 8 of 12 | **26**
PyChase | 4 of 4 | 3 of 3 | 11 of 11 | 8 of 12 | **26**
Our line-based check | 0 of 4 | 0 of 3 | 4 of 11 | 12 of 12 | **16**
PMD CPD | 0 of 4 | 0 of 3 | 4 of 11 | 10 of 12 | **14**
pylint's `symilar` | 0 of 4 | 0 of 3 | 4 of 11 | 7 of 12 | **11**
jscpd, default settings | 0 of 4 | 0 of 3 | 8 of 11 | 0 of 12 | **8**
{% endcall %}

The split is clean. Every tool that ignores names found both renamed groups, and no tool that compares names found either. The method of matching matters less: jscpd goes from 8 to 30 with two flags.

## Volume: how much there is to read

{% call table("Detector", "Time", "Reports", "Separate places", "Lines flagged") %}
jscpd, default settings | 0.5 s | 1,054 | 1,968 | 23,552
jscpd, told to ignore names | 0.9 s | 7,256 | 13,042 | 115,725
Our line-based check | 1.8 s | 6,082 | 15,616 | 59,514
PMD CPD | 3.2 s | 3,894 | 8,757 | 46,599
Our scanner | 3.9 s | 758 | 3,082 | 41,714
PyChase | 39 s | 50,832 | 4,647 | 102,525
Clone Digger, at distance 20 | 52 s | 583,069 | 35,188 | 136,132
pyDoppelgangerHunt | 126 s | 6,902 | 2,649 | 35,991
pylint's `symilar` | 425 s | 881 | 1,760 | 23,543
{% endcall %}

The tools count reports in different ways, so compare the places and the lines. jscpd with its two flags marks a quarter of the codebase, and Clone Digger marks nearly a third. Nobody will read that much, so the order of the reports matters.

## Precision: are the reports worth merging?

We drew pairs of copies from every tool's output, removed the tool names and shuffled the pairs. A reviewer agent then gave each pair one of three verdicts:

- **Merge:** the same logic, worth one shared definition.
- **Weak:** similar, and not worth merging. Examples are a few trivial lines, or two layers that are kept apart on purpose.
- **No:** the same shape and different logic.

{% set verdicts = [
  ("pyDoppelgangerHunt", [0, 10, 0], [10, 0, 0]),
  ("our scanner, own ranking", none, [9, 1, 0]),
  ("jscpd, ignoring names", [1, 4, 5], [6, 4, 0]),
  ("PyChase", [0, 0, 10], [4, 5, 1]),
  ("our scanner, by size", [1, 8, 1], [2, 7, 1]),
  ("our line-based check", [1, 9, 0], [2, 8, 0]),
  ("PMD CPD", [3, 7, 0], [2, 8, 0]),
  ("symilar", [3, 6, 1], [2, 8, 0]),
  ("jscpd, default settings", [1, 9, 0], [1, 9, 0]),
  ("Clone Digger", [0, 1, 9], [0, 7, 3]),
] %}
{% call figure(424,
     title="Ten random reports and the top ten, for each detector",
     desc="One row for each detector, with ten stops for ten random reports and ten stops for its top ten. A filled stop is a report worth merging. At random, no detector has more than three filled stops. In the top ten, pyDoppelgangerHunt has ten, our scanner has nine by its own ranking, jscpd has six when it ignores names, PyChase has four, and the others have two or fewer. The table below has every number.",
     caption="Each stop is one report. The top 10 are the largest reports, except where our scanner uses its own ranking.") %}
{{ note(212, 22, "10 random reports", "name") }}
{{ note(480, 22, "Its top 10 reports", "name") }}
{% for name, random, largest in verdicts %}
{% set y = 54 + 32 * loop.index0 %}
{{ note(192, y + 5, name, "end") }}
{% for x, counts in [(220, random), (488, largest)] %}
{% if counts %}
<path class="map-axis" d="M{{ x }} {{ y }}h180"/>
{% for i in range(10) %}
{% set verdict = "merge" if i < counts[0] else "weak" if i < counts[0] + counts[1] else "no" %}
<circle class="map-dot {{ verdict }}" cx="{{ x + 20 * i }}" cy="{{ y }}" r="{{ 3 if verdict == "no" else 7 }}"/>
{% endfor %}
{{ note(x + 200, y + 5, counts[0], "name") }}
{% else %}
{{ note(x - 8, y + 5, "the same ten as by size", "muted") }}
{% endif %}
{% endfor %}
{% endfor %}
<circle class="map-dot merge" cx="220" cy="398" r="7"/>{{ note(234, 403, "worth merging", "key") }}
<circle class="map-dot weak" cx="368" cy="398" r="7"/>{{ note(382, 403, "similar, leave it", "key") }}
<circle class="map-dot no" cx="520" cy="398" r="3"/>{{ note(532, 403, "not the same logic", "key") }}
{% endcall %}

{% call table("Detector", "10 random reports: merge, weak, no", "10 largest reports: merge, weak, no") %}
pyDoppelgangerHunt | 0, 10, 0 | **10**, 0, 0
jscpd, told to ignore names | 1, 4, 5 | **6**, 4, 0
PyChase | 0, 0, 10 | **4**, 5, 1
Our scanner | 1, 8, 1 | **2**, 7, 1
Our line-based check | 1, 9, 0 | **2**, 8, 0
PMD CPD | 3, 7, 0 | **2**, 8, 0
pylint's `symilar` | 3, 6, 1 | **2**, 8, 0
jscpd, default settings | 1, 9, 0 | **1**, 9, 0
Clone Digger, at distance 20 | 0, 1, 9 | **0**, 7, 3
{% endcall %}

Our scanner also has its own ranking, by the number of lines a merge would remove. Nine of its top ten were worth merging. That judge was told how often each block repeats, and the other judges were not. Without that help the score is five of ten.

Three results stand out:

- **A random report is rarely worth merging.** Only 10 of 90 were, across all the tools.
- **Ranking matters more than detection.** pyDoppelgangerHunt goes from 0 of 10 at random to 10 of 10 on its largest reports. jscpd goes from 1 to 6.
- **Ignoring every name has a cost.** PyChase drops every name, and Clone Digger at distance 20 accepts most differences, so two unrelated enums look the same. Of their 20 random reports, 19 were wrong.

## Overlap: do the tools find different things?

The judges marked 48 pairs as worth merging. We looked for each pair in every tool's full output:

{% call table("Detector", "Of the 48 pairs", "Found by no other tool") %}
Clone Digger, at distance 20 | 37 | 0
PyChase | 32 | 2
jscpd, told to ignore names | 27 | 1
pyDoppelgangerHunt | 25 | 1
Our scanner | 24 | 2
PMD CPD | 13 | 0
pylint's `symilar` | 9 | 1
Our line-based check | 9 | 0
jscpd, default settings | 8 | 0
{% endcall %}

The tools that report the most also contain the most. The best pair of tools, PyChase with Clone Digger, contains 43 of the 48. Without Clone Digger, the best is jscpd with PyChase, at 39.

This measurement favours tools that report long passages. Our scanner and pyDoppelgangerHunt report one function at a time. When the copy is a whole class, none of their reports covers half of it.

## The tools, one by one

{% call entry("jscpd 5.5.0") %}
How it works | It splits code into tokens and looks for repeated runs. `--ignore-identifiers` and `--ignore-literals` make it ignore names and values. It reads many languages.
Good | It is fast, mature and widely used, and it writes JSON, SARIF, HTML and Markdown.
Watch for | It reports pairs in no useful order, and it knows nothing about classes or public APIs. It needs Node.
{% endcall %}

{% call entry("pyDoppelgangerHunt 1.0.0") %}
How it works | It compares functions and blocks as syntax trees. Each name gets a placeholder, and the same name always gets the same one. Python only.
Good | Its largest reports were whole functions of 60 to 80 lines. It has a baseline file and a mode that reads only the changes in a pull request.
Watch for | By default it skips a function whose body is one statement. Our constructors are a single `return cls(...)`, so it saw none of them until we passed `--complex-expressions`. Its defaults found 14 of the 30 copies. It can write a patch, but it types the new parameters as `Any`. It is a new project with one author.
{% endcall %}

{% call entry("Clone Digger, the 2026 revival") %}
How it works | It finds the pattern that two pieces of code share, and counts the holes where they differ. Python only.
Good | It found every copy at distance 20. The holes are the parameters that a shared function would need, but its JSON report leaves them out.
Watch for | At its default distance of 5 it found 23 copies and neither renamed group, because each renamed field counts as a hole. At 20 it reports 583,069 pairs. The licence is GPL-3.0.
{% endcall %}

{% call entry("PyChase 0.1.0") %}
How it works | It keeps only the kind of each node in the syntax tree and drops every name and value. Python only.
Good | It found two pairs worth merging that no other tool found.
Watch for | All ten of its random reports were wrong. The project calls itself an alpha.
{% endcall %}

{% call entry("PMD CPD 7.31.0") %}
How it works | It looks for repeated runs of tokens, like jscpd. It needs Java.
Watch for | It accepts `--ignore-identifiers` and `--ignore-literals` for Python and does nothing with them. The two reports were identical to the byte. It also skipped one file that has an f-string over several lines.
{% endcall %}

{% call entry("`symilar`, from pylint 3.3.9") %}
How it works | It looks for identical lines, and can leave out comments, docstrings, imports and signatures.
Watch for | It found no renamed copies, and it took seven minutes.
{% endcall %}

{% call entry("Our scanner and our line-based check") %}
The scanner | A prototype that compares function bodies three times and ignores more names each time. It then grades a group by what differs: one noun, one type, only values, or unrelated fields. It also marks public modules. The code is [in the example](https://github.com/miri-whl/edlc/blob/main/examples/clone-bench/scanner.py).
The line-based check | The duplicate finder we already ran. It looks for identical lines, so it cannot see a renamed copy. Its code is private.
{% endcall %}

### Two tools we could not score

- **NiCad 7.0** ran, but it could not parse nine of the ten test files. Its Python grammar is older than annotated assignments such as `total: int = Field(...)`, which every Pydantic model uses.
- **Dolos 2.10** compares whole files, because it was built to find plagiarism. It cannot see copies inside one file, and it cannot point at a method.

We did not run SonarQube or the duplicate inspection in PyCharm and Qodana.

## Run it yourself

The [clone-bench example](https://github.com/miri-whl/edlc/tree/main/examples/clone-bench) holds the 30 copies, the exact command for each detector, the script that runs and scores them, and the raw output. The copies come from private code, so we rewrote them as a made-up shop and kept their structure. You need Python 3.11 or newer:

```
git clone https://github.com/miri-whl/edlc
cd edlc/examples/clone-bench
python run.py
```

The first run downloads the tools at the versions we tested. The script skips a tool when the program that starts it is missing, and the [README](https://github.com/miri-whl/edlc/blob/main/examples/clone-bench/README.md) lists what each one needs.

The script covers recall only. It runs eight setups, two of them jscpd, and leaves out our line-based check. Five of the eight find as many copies as they did in the private codebase. Three differ:

{% call table("Detector", "Private codebase", "Public copies", "Why") %}
Our scanner | 30 of 30 | 18 of 30 | It reports a repeated route block only when three files have it, and the public set has two
pyDoppelgangerHunt | 26 of 30 | 15 of 30 | It ignores code that is very common in what it scans, and in a small set the 11 identical copies are common
pylint's `symilar` | 11 of 30 | 14 of 30 | We did not look into it
{% endcall %}

The other measurements need the whole codebase, so you cannot repeat them. The repository has their totals and [a verdict for each judged pair](https://github.com/miri-whl/edlc/blob/main/examples/clone-bench/results/judged.csv).

## Thirty years of research

Finding renamed copies is an old problem with known answers. The tools in this test use ideas from these papers:

{% call table("Year", "Work", "The idea", "Where it appears here") %}
1995 | Baker, *dup* | Two passages match when consistent renaming turns one into the other | The two jscpd flags, pyDoppelgangerHunt
1998 | Baxter and others, *CloneDR* | Compare syntax trees by hashing their parts | Our scanner
2002 | Kamiya and others, *CCFinder* | Compare tokens, with names replaced by one symbol | jscpd, PMD CPD
2007 | Jiang and others, *DECKARD* | Describe each tree with numbers and group the near matches | PyChase
2007 | Bellon and others | Test detectors against copies that a person has judged | This test
2008 | Roy and Cordy, *NiCad* | Lay the code out the same way, rename, then compare lines | NiCad
2008 | Bulychev and Minea, *Clone Digger* | Find the pattern two trees share, and measure the holes | Clone Digger
2016 | Sajnani and others, *SourcererCC* | Use an index to compare very large codebases | pyDoppelgangerHunt
{% endcall %}

Deciding what to merge is the harder half, and there is less help with it for Python. A [2005 study](https://www.comp.nus.edu.sg/~damithch/files/An%20Empirical%20Study%20on%20Limits%20of%20Clone%20Unification%20Using%20Generics%20SEKE2005.pdf) looked at the limits of merging copies with generics: many copies differ in more than their types. A 2015 study asked when two copies can be merged without changing what the code does, and it covered Java. We found no tool that asks this for a Pydantic model, so the [merge rules](../index.html#merge-keep-the-public-shape) in the lesson are our own.

Asking a language model is no shortcut yet. A [2024 study](https://arxiv.org/abs/2407.02402) of GPT-3.5 and GPT-4 found that neither was impressively accurate at spotting copies. Both were weakest on different code that does the same thing.

## The limits of this test

- **One codebase.** It is mostly one style of Python, with FastAPI, Pydantic and SQLAlchemy.
- **The known copies came from our own scanner's audit.** That favours our scanner on recall. The other three measurements do not share the problem.
- **Small samples.** Each sample has ten reports, and one of two judges read each pair. In the round of largest reports, one judge said merge 18 times out of 45 and the other 11 times. A difference of two between tools means nothing.
- **Rough times.** They come from one laptop with other work running. Use them to tell seconds from minutes.
- **Type 4 was not tested.** We also left out jscpd's experimental mode that compares meaning.

{% call sources() %}
The public test: [examples/clone-bench](https://github.com/miri-whl/edlc/tree/main/examples/clone-bench), with the copies, commands, scorer and raw output
Internal report: an evaluation of clone detectors, December 29, 2026
The tools: [jscpd](https://github.com/kucherenko/jscpd), [pyDoppelgangerHunt](https://github.com/jonathanschaab/pyDoppelgangerHunt) at commit `b9966dd`, [Clone Digger](https://github.com/mathbeal/clonedigger-revival) at `db4aa59`, [PyChase](https://github.com/Rudra644/PyChase) at `aa2548e`, [PMD CPD](https://docs.pmd-code.org/latest/pmd_userdocs_cpd.html), [pylint](https://github.com/pylint-dev/pylint), [NiCad](https://github.com/CordyJ/Open-NiCad) and [Dolos](https://github.com/dodona-edu/dolos)
B. S. Baker, [On finding duplication and near-duplication in large software systems](https://doi.org/10.1109/WCRE.1995.514697), WCRE 1995
I. D. Baxter and others, Clone detection using abstract syntax trees, ICSM 1998
T. Kamiya, S. Kusumoto and K. Inoue, CCFinder: a multilinguistic token-based code clone detection system for large scale source code, IEEE TSE, 2002
L. Jiang and others, [DECKARD: scalable and accurate tree-based detection of code clones](https://www.cs.ucdavis.edu/~su/publications/icse07.pdf), ICSE 2007
S. Bellon and others, [Comparison and evaluation of clone detection tools](https://plg.uwaterloo.ca/~migod/846/papers/bellon-tse07.pdf), IEEE TSE, 2007
C. K. Roy and J. R. Cordy, [NICAD](https://www.cs.usask.ca/~croy/papers/2008/RC_ICPC08_NICAD.pdf), ICPC 2008
P. Bulychev and M. Minea, [Duplicate code detection using anti-unification](https://clonedigger.sourceforge.net/duplicate_code_detection_bulychev_minea.pdf), SYRCoSE 2008
H. Sajnani and others, [SourcererCC: scaling code clone detection to big code](https://arxiv.org/abs/1512.06448), ICSE 2016
H. A. Basit, D. C. Rajapakse and S. Jarzabek, [An empirical study on limits of clone unification using generics](https://www.comp.nus.edu.sg/~damithch/files/An%20Empirical%20Study%20on%20Limits%20of%20Clone%20Unification%20Using%20Generics%20SEKE2005.pdf), SEKE 2005
N. Tsantalis, D. Mazinanian and G. P. Krishnan, [Assessing the refactorability of software clones](https://doi.org/10.1109/TSE.2015.2448531), IEEE TSE, 2015
Z. Zhang and T. Saber, [Assessing the code clone detection capability of large language models](https://arxiv.org/abs/2407.02402), 2024
{% endcall %}
