"""Write the Python section's page sources from the rule pages house-rules ships.

Reads the pages and drawings at one release tag of miri-py and writes
src/pages/tools/house-rules/python/index.html, and <rule>/index.html beside it.
scripts/build.py then renders them. Run both with `make rules`.
"""

import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/miri-whl/miri-py"
DOCS = "house-rules/src/house_rules/docs"
SECTION = ROOT / "src/pages/tools/house-rules/python"

# How the index groups the rules. A rule missing here stops the build.
GROUPS = [
    ("Types that say something", "types", "Raw data and vague annotations turn type checking off, and no error says so.",
     ["bare-container-annotation", "any-in-annotation", "raw-json-dict", "isinstance-shape-test"]),
    ("Enums and state", "state", "An enum or the object that holds it answers for its own states. These rules find code that answers for it.",
     ["enum-no-str-alias", "state-compare", "state-write"]),
    ("The shape of the code", "shape", "These two find code that a reader or a caller can easily get wrong.",
     ["nested-if-in-loop", "record-spill"]),
]

# Rules merged in miri-py that no release has yet: when the site added each, what it finds, why it matters. When a
# release has one, the check on GROUPS stops the build: move the rule from here to GROUPS.
NEXT = [
    ("tuple-record", "2026-12-30",
     "A tuple type with two or more places, such as `tuple[int, str]`",
     "Its places have no names, so two of one type can be swapped unseen"),
    ("complex-function", "2026-12-30",
     "A function with more paths through it than a limit the repository sets",
     "A linter's limit stops only a function worse than the worst one you have. This holds how many there are"),
]
# The commit of miri-py that the page of an unreleased rule comes from.
NEXT_COMMIT = "352b6cdd2406297f1a5b308ee54d1436a322e396"
# complex-function has no page in miri-py, because the runner counts it. Its page here is written by hand.
NEXT_PAGES = ["tuple-record"]

# The drawings' fixed colours, as classes that style.css gives a light and a dark value.
BOXES = {"#b9852a": "finding", "#d3d5dc": "step", "#c8102e": "bug", "#2d7a4f": "fix"}
TEXTS = {"#1d1d1f": "", "#7a5410": "finding", "#4a4f5c": "step", "#6b7080": "step", "#c8102e": "bug", "#2d7a4f": "fix"}


def source(tag: str) -> Path:
    """The files of a release or a commit, fetched once into the ignored .generated folder."""
    folder = ROOT / ".generated" / tag
    if not (folder / DOCS).is_dir():
        git = ["git", "-c", "advice.detachedHead=false", "-C", str(folder)]
        folder.mkdir(parents=True, exist_ok=True)
        subprocess.run([*git, "init", "-q"], check=True)
        subprocess.run([*git, "fetch", "-q", "--depth", "1", f"{REPO}.git", tag], check=True)
        subprocess.run([*git, "checkout", "-q", "FETCH_HEAD"], check=True)
    return folder / DOCS


def inline(text: str, tag: str) -> str:
    """Code spans, bold and links. Code is set aside first, so nothing inside it changes."""
    spans: list[str] = []

    def keep(match: re.Match[str]) -> str:
        spans.append(f"<code>{html.escape(match[1], quote=False)}</code>")
        return f"\0{len(spans) - 1}\0"

    def link(match: re.Match[str]) -> str:
        name, target = match[1], match[2]
        if target.startswith("../"):
            target = f"{REPO}/blob/{tag}/{DOCS}/{target[3:]}"
        return f'<a href="{target}">{name}</a>'

    text = html.escape(re.sub(r"`([^`]+)`", keep, text), quote=False)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)
    return re.sub(r"\0(\d+)\0", lambda m: spans[int(m[1])], text)


def drawing(svg: str, rule: str) -> str:
    """The rule's drawing, inline, with classes in place of its colours and fonts."""
    title = re.search(r"<title>(.*?)</title>", svg, re.S)[1]
    view = re.search(r'viewBox="([^"]+)"', svg)[1]
    body = svg[svg.index("</title>") + 8:svg.rindex("</svg>")]

    def element(match: re.Match[str]) -> str:
        name, attrs = match[1], match[2]
        fill = re.search(r' fill="([^"]+)"', attrs)
        stroke = re.search(r' stroke="([^"]+)"', attrs)
        if name == "rect":
            css = f"draw-box {BOXES[stroke[1]]}"
        elif name == "path":
            css = "draw-call"
        else:
            css = f"draw-text {TEXTS[fill[1]]}".strip() + (" code" if "monospace" in attrs else "")
            css += " title" if 'font-weight="700"' in attrs else ""
            css += " mid" if 'text-anchor="middle"' in attrs else " end" if 'text-anchor="end"' in attrs else ""
        attrs = re.sub(r' (fill|stroke|stroke-width|font-family|font-size|font-weight|text-anchor)="[^"]*"', "", attrs)
        return f'<{name} class="{css}"{attrs}'

    body = re.sub(r"<(rect|path|text)((?: [\w-]+=\"[^\"]*\")*)", element, body)
    body = re.sub(r"\n\s*<text[^>]*></text>", "", body)
    left = set(re.findall(r"#[0-9a-fA-F]{6}", body))
    if left:
        sys.exit(f"{rule}: colours with no class: {sorted(left)}")
    marker = ('<defs><marker id="call" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
              'orient="auto-start-reverse"><path class="draw-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>')
    return (f'<figure>\n<div class="scroll">\n<svg class="drawing" viewBox="{view}" role="img" aria-labelledby="draw-t">\n'
            f'<title id="draw-t">{title}</title>\n{marker}{body.rstrip()}\n</svg>\n</div>\n</figure>')


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")


def body(markdown: str, svg: str, rule: str, tag: str) -> str:
    """The rule pages' own subset of markdown, as HTML."""
    out: list[str] = []
    fences = re.split(r"^```(\w*)\n(.*?)^```$", markdown, flags=re.S | re.M)
    for at in range(0, len(fences), 3):
        for block in re.split(r"\n\s*\n", fences[at].strip()):
            block = block.strip()
            if not block:
                continue
            if block.startswith("## "):
                out.append(f'<h2 id="{slug(block[3:])}">{inline(block[3:], tag)}</h2>')
            elif block.startswith("!["):
                out.append(drawing(svg, rule))
            elif block.startswith("> "):
                out.append(f"<blockquote><p>{inline(re.sub(r'^> ?', '', block, flags=re.M), tag)}</p></blockquote>")
            elif block.startswith("- "):
                items = re.split(r"^- ", block, flags=re.M)[1:]
                out.append("<ul>\n" + "\n".join(f"<li>{inline(i.strip(), tag)}</li>" for i in items) + "\n</ul>")
            elif block in ("Flagged:", "Left alone:"):
                out.append(f'<p class="verdict {"bug" if block == "Flagged:" else "fix"}">{block[:-1]}</p>')
            else:
                out.append(f"<p>{inline(block, tag)}</p>")
        if at + 2 < len(fences):
            out.append(f"<pre><code>{html.escape(fences[at + 2].rstrip(), quote=False)}</code></pre>")
    return "\n".join(out)


def page(title: str, about: str, main: str) -> str:
    """One page's source: finished content for scripts/build.py to put in the site's frame."""
    return f"""---
title: {html.escape(title)}
description: {html.escape(about)}
---
<!-- Generated by scripts/python_rules.py. Do not edit: run `make rules`. -->
{main}
"""


# A line to end a page with, for a rule that one of our lessons is about.
LESSONS = {
    "tuple-record": '<p>Our lesson <a href="../../../../lessons/named-values/index.html">Name the values you return</a> tests '
                    "which fixes stop a swap. A frozen dataclass needs <code>kw_only=True</code> to stop one where it is built.</p>\n",
}


def write_rule(rule: str, ref: str, release: str, where: str, near: list[tuple[str, str]], lesson: str = "") -> None:
    """One rule's page, from its page and drawing in miri-py at a tag or a commit."""
    docs = source(ref)
    text = (docs / f"rules/{rule}.md").read_text()
    severity, revision = re.search(r"\*\*Severity\*\* (\w+) · \*\*Revision\*\* (\d+)", text).groups()
    finds = re.search(r"^\*\*Finds:\*\* (.*?)\n\n", text, re.S | re.M)[1]
    rest = text[text.index("ast-grep prints this message"):]
    links = "\n".join(f'<a href="../{r}/index.html">{label}: <code>{r}</code></a>' for r, label in near)
    content = f"""<h1><code>{rule}</code></h1>
<p class="lede">{inline(finds, ref)}</p>
<p>Severity: {severity}. Revision: {revision}. {release}</p>
{body(rest, (docs / f"rules/{rule}.svg").read_text(), rule, ref)}
{lesson}<nav class="near" aria-label="Other rules">
{links}
</nav>
<section class="sources">
<h2 id="sources">Sources</h2>
<ul>
<li>This page is generated from <a href="{REPO}/blob/{ref}/{DOCS}/rules/{rule}.md"><code>{rule}.md</code></a> and its drawing, {where}.</li>
</ul>
</section>"""
    about = f"The house rule {rule}: why it exists, a drawing of the bug it stops, the code it flags and leaves alone, and how to fix a finding."
    out = SECTION / rule / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(f"{rule}: a house rule for Python", about, content))


def main() -> None:
    tag = sys.argv[1]
    version = tag.removeprefix("house-rules-v")
    docs = source(tag)
    rows = dict(re.findall(r"^\| \[`([\w-]+)`\]\([^)]*\) \| (.*) \|$", (docs / "rules.md").read_text(), re.M))
    order = [rule for *_, rules in GROUPS for rule in rules]
    if set(order) != set(rows):
        sys.exit(f"GROUPS and the release disagree on: {sorted(set(order) ^ set(rows))}")

    for at, rule in enumerate(order):
        near = [(order[at - 1], "Previous")] if at else []
        near += [(order[at + 1], "Next")] if at + 1 < len(order) else []
        write_rule(rule, tag, f"From house-rules {version}.", f"at the tag <code>{tag}</code>", near)
    for rule in NEXT_PAGES:
        write_rule(rule, NEXT_COMMIT, "In the next house-rules release.",
                   f"at commit <code>{NEXT_COMMIT[:7]}</code>, because no release has the rule yet",
                   [(other, "Next") for other, *_ in NEXT if other != rule], LESSONS.get(rule, ""))

    groups = []
    for name, anchor, intro, rules in GROUPS:
        lines = []
        for rule in rules:
            severity, finds, why = rows[rule].split(" | ")
            lines.append(f'<tr><td><a href="{rule}/index.html"><code>{rule}</code></a></td>'
                         f"<td>{inline(finds, tag)}</td><td>{inline(why, tag)}</td></tr>")
        groups.append(f'<h2 id="{anchor}">{name}</h2>\n<p>{intro}</p>\n<div class="scroll">\n<table class="rules">\n'
                      "<thead><tr><th>Rule</th><th>What it finds</th><th>Why it matters</th></tr></thead>\n<tbody>\n"
                      + "\n".join(lines) + "\n</tbody>\n</table>\n</div>")
    upcoming = "\n".join(f'<tr><td><a href="{rule}/index.html"><code>{rule}</code></a> <!--new {added}--><br>next release</td>'
                         f"<td>{inline(finds, tag)}</td><td>{inline(why, tag)}</td></tr>"
                         for rule, added, finds, why in NEXT)
    content = f"""<h1>Python: the rules, explained</h1>
<p class="lede">Nine rules for Python code that a type checker passes without a word. Each has a page with the reason for it, a drawing of the bug it stops, the code it flags, the code it leaves alone, and the fix.</p>
<div class="status">
<p><span class="tag runs">runs</span> These rules ship in house-rules {version}. Their pages are generated from that release, and the examples on them are the cases each rule is tested on.</p>
</div>
{chr(10).join(groups)}
<h2 id="next-release">In the next release</h2>
<p>These two are merged in house-rules, and miri-py runs them today. No release has them yet, so the tag below does not install them.</p>
<div class="scroll">
<table class="rules">
<thead><tr><th>Rule</th><th>What it finds</th><th>Why it matters</th></tr></thead>
<tbody>
{upcoming}
</tbody>
</table>
</div>
<p><code>complex-function</code> is off until a repository sets a <code>threshold</code> under <code>[complexity]</code>. The runner counts it itself, because ast-grep cannot count complexity.</p>
<h2 id="use-them">Use them in your repository</h2>
<ol>
<li>Install house-rules as a development dependency, pinned to the tag <code>{tag}</code>.</li>
<li>Name the folders to scan in <code>house-rules.toml</code>.</li>
<li>Run <code>house-rules baseline</code>. Today's count for each rule becomes its ceiling, so old code does not block you.</li>
<li>Run <code>house-rules check</code> before each commit and in CI. A count may fall and never rise.</li>
</ol>
<p>The <a href="{REPO}/tree/{tag}/house-rules">house-rules README</a> has the lines to paste for each step. The <a href="../index.html">house-rules page</a> explains how the runner works, and the <a href="../../ast-grep/index.html">ast-grep page</a> shows how to write a rule of your own.</p>
<h2 id="local-rules">Local rules</h2>
<p>A repository can add rules of its own in <code>.house-rules/rules/</code>, with their tests in <code>.house-rules/rule-tests/</code>. miri-py has one, <code>outcome-status-compare</code>.</p>
<h2 id="how-the-pages-are-made">How the pages are made</h2>
<p>The script <code>house-rules/scripts/rule_docs.py</code> in miri-py builds each page from three sources:</p>
<ul>
<li>The rule's YAML file in <code>house-rules/src/house_rules/rules/</code> gives the message, the reason and the fix.</li>
<li>Its test file in <code>house-rules/rule-tests/</code> gives the examples.</li>
<li><code>house-rules/src/house_rules/manifest.json</code> gives the severity and the revision.</li>
</ul>
<p>One test fails when a page no longer matches its sources. Another checks that the flagged code in each drawing really is flagged and that its fix is not. A page written by hand would be a second copy of the rule, and nothing would fail when the two drifted apart. The <a href="../../../lessons/one-check/index.html#copies-drift">lesson on copies</a> tells what such copies cost us.</p>
<p><code>house-rules rules &lt;id&gt;</code> prints the same page for the version a repository has installed.</p>
<section class="sources">
<h2 id="sources">Sources</h2>
<ul>
<li><a href="{REPO}/blob/{tag}/{DOCS}/rules.md"><code>rules.md</code></a> and the rule pages beside it, at the tag <code>{tag}</code></li>
<li><code>house-rules/scripts/rule_docs.py</code>, <code>house-rules/tests/test_rule_docs.py</code>, <code>.house-rules/rules/outcome-status-compare.yml</code></li>
</ul>
</section>"""
    about = "The nine house rules for Python, each with its own page: why it exists, a drawing of the bug it stops, examples and the fix."
    (SECTION / "index.html").write_text(page("Python: the rules, explained", about, content))
    print(f"{SECTION.relative_to(ROOT)}/: {len(order)} rule pages from {tag}")


if __name__ == "__main__":
    main()
