"""Build the site: render src/pages and copy src/static, into docs/.

A page is a `.md` file: a title and a description at the top, then Markdown with
the macros of src/templates/macros.html. An `.html` page is finished content
that a script wrote, and goes into the same frame as it is.

Everything in docs/ comes from here. Run it with `make build`. It writes only
the files that changed, and it fails on a file in docs/ that has no source.
"""

import re
import sys
import tomllib
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markdown_it import MarkdownIt
from markdown_it.rules_core import StateCore
from markdown_it.token import Token

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PAGES = SRC / "pages"
STATIC = SRC / "static"
OUT = ROOT / "docs"

HEAD = re.compile(r"---\ntitle: (?P<title>.+)\ndescription: (?P<description>.+)\n---\n")
HEADING_ID = re.compile(r"\s*\{ #([\w-]+) \}$")


def slug(heading: str) -> str:
    """A heading as an id, without its number, its markup or its tags."""
    words = re.sub(r"<span.*?</span>|<[^>]+>", "", heading)
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\d+\. ", "", words).lower()).strip("-")


def mark_page(state: StateCore) -> None:
    """Give each `##` an id, take one written as { #id }, and mark the lede under the title."""
    for at, token in enumerate(state.tokens):
        if token.type == "heading_open":
            _mark_heading(token, state.tokens[at + 1])
        if token.type == "heading_close" and token.tag == "h1" and at + 1 < len(state.tokens):
            following = state.tokens[at + 1]
            if following.type == "paragraph_open":
                following.attrSet("class", "lede")


def _mark_heading(token: Token, words: Token) -> None:
    given = HEADING_ID.search(words.content)
    if given:
        last = words.children[-1]
        last.content = HEADING_ID.sub("", last.content)
        token.attrSet("id", given[1])
    elif token.tag == "h2":
        token.attrSet("id", slug(words.content.replace("`", "")))


def markdown() -> MarkdownIt:
    """CommonMark, with HTML let through for the few places that need it."""
    md = MarkdownIt("commonmark", {"html": True})
    md.core.ruler.push("mark_page", mark_page)
    return md


class Blocks:
    """The HTML that block macros make, kept out of Markdown's way until the end."""

    def __init__(self, md: MarkdownIt) -> None:
        self.md = md
        self.made: list[str] = []

    def keep(self, html: str) -> str:
        """Put a macro's HTML aside and leave a marker in its place."""
        self.made.append(html.strip("\n"))
        return f"\n\n<!--block {len(self.made) - 1}-->\n\n"

    def restore(self, html: str) -> str:
        return re.sub(r"<!--block (\d+)-->", lambda mark: self.made[int(mark[1])], html)

    def inline(self, text: str) -> str:
        """Markdown inside one line: code, links, bold."""
        return self.md.renderInline(text.strip())

    def lines(self, text: str) -> list[str]:
        """The lines of a macro's block, without the blank ones."""
        return [self.inline(line) for line in text.splitlines() if line.strip()]

    def rows(self, text: str, width: int) -> list[list[str]]:
        """The lines of a block, cut into cells at " | ". Every line must have `width` cells."""
        table = []
        for line in filter(None, map(str.strip, text.splitlines())):
            cells = line.split(" | ")
            if len(cells) != width:
                raise ValueError(f"{len(cells)} cells where {width} belong: {line}")
            table.append([self.inline(cell) for cell in cells])
        return table


def url(path: str) -> str:
    """A page's address from the top of the site."""
    return f"{path}/index.html" if path else "index.html"


def is_under(path: str, parent: str) -> bool:
    """Whether `path` is inside `parent`. Home is nobody's parent here."""
    return bool(parent) and path.startswith(f"{parent}/")


def sidebar(nav: list[dict], here: str, parent: str = "") -> list[dict]:
    """The entries directly under `parent`; only the open one shows its children."""
    items = []
    for entry in nav:
        path = entry["path"]
        if path.rpartition("/")[0] != parent or (parent and not path):
            continue
        current = "page" if path == here else "true" if is_under(here, path) else ""
        children = sidebar(nav, here, path) if current and path else []
        items.append({"label": entry["label"], "url": url(path), "current": current, "children": children})
    return items


def crumbs(nav: list[dict], here: str) -> list[dict]:
    """Every level from Home to the page. A top-level page has none."""
    parts = here.split("/")
    if len(parts) < 2:
        return []
    labels = {entry["path"]: entry["label"] for entry in nav}
    paths = ["", *("/".join(parts[: n + 1]) for n in range(len(parts)))]
    return [{"label": labels.get(path, path.rpartition("/")[2]), "url": url(path)} for path in paths]


def content(text: str, source: Path, start: int, md: MarkdownIt) -> str:
    """A `.md` page's content as HTML: the macros first, then Markdown.

    `start` is the line its content begins on, so that an error names the right line.
    """
    blocks = Blocks(md)
    env = Environment(
        loader=FileSystemLoader(SRC / "templates"),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters.update(block=blocks.keep, inline=blocks.inline, lines=blocks.lines, rows=blocks.rows)
    # A fresh copy of the macros for each page, so figures count from 1.
    macros = {k: v for k, v in vars(env.get_template("macros.html").make_module()).items() if not k.startswith("_")}
    code = env.compile("\n" * start + text, filename=str(source))
    template = env.template_class.from_code(env, code, env.make_globals(None))
    html = blocks.restore(md.render(template.render(macros)))
    # A macro written inside quotes would reach the reader as it is.
    if "{{" in html and "{% raw %}" not in text:
        at = html.index("{{")
        raise ValueError(f"this was not rendered: {html[at:at + 60]}")
    return html


def moved(target: str) -> str:
    """The page left at an old address: it sends the reader on, and links there too."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>This page has moved</title>
  <meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
  <p>This page has moved. <a href="{target}">Open the new page</a>.</p>
</body>
</html>
"""


def render() -> dict[Path, bytes]:
    """Every file the site holds, by its path in docs/."""
    site = tomllib.loads((SRC / "site.toml").read_text())
    if not re.fullmatch(r"(G-[A-Z0-9]+)?", site["analytics"]["id"]):
        sys.exit("src/site.toml: the analytics id must look like G-ABC123, or be empty")
    # The sources are our own, so nothing is escaped on the way through.
    env = Environment(
        loader=FileSystemLoader(SRC / "templates"), undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True
    )
    base = env.get_template("base.html")
    md = markdown()

    files = {path.relative_to(STATIC): path.read_bytes() for path in STATIC.rglob("*") if path.is_file()}
    for source in sorted([*PAGES.rglob("*.md"), *PAGES.rglob("*.html")]):
        name = source.relative_to(PAGES).with_suffix(".html")
        here = "" if name.parent == Path() else name.parent.as_posix()
        text = source.read_text()
        head = HEAD.match(text)
        shown = source.relative_to(ROOT).as_posix()
        if not head:
            sys.exit(f"{shown}: the page must start with ---, title:, description: and ---")
        if name in files:
            sys.exit(f"{shown}: another source already makes this page")
        body = text[head.end():]
        try:
            html = body if source.suffix == ".html" else content(body, source, head[0].count("\n"), md)
        except Exception as error:
            error.add_note(f"while building {shown}")
            raise
        files[name] = base.render(
            title=head["title"],
            description=head["description"],
            content=html,
            root="../" * len(name.parent.parts),
            nav=sidebar(site["nav"], here),
            crumbs=crumbs(site["nav"], here),
            contact=site["contact"],
            analytics=site["analytics"],
            source=shown,
        ).encode()
    for move in site.get("moved", []):
        name = Path(url(move["from"]))
        if name in files or Path(url(move["to"])) not in files:
            sys.exit(f"src/site.toml: {move['from']} still has a page, or {move['to']} has none")
        files[name] = moved("../" * len(name.parent.parts) + url(move["to"])).encode()
    missing = [entry["path"] for entry in site["nav"] if Path(url(entry["path"])) not in files]
    if missing:
        sys.exit(f"src/site.toml lists pages that have no source: {missing}")
    return files


def main() -> None:
    files = render()
    changed = 0
    for name, data in files.items():
        out = OUT / name
        if not out.is_file() or out.read_bytes() != data:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            changed += 1
    print(f"docs/: {len(files)} files, {changed} changed")
    found = {path.relative_to(OUT) for path in OUT.rglob("*") if path.is_file() and path.name != ".DS_Store"}
    if strays := sorted(found - set(files)):
        sys.exit("These files in docs/ have no source in src/. Delete them:\n" + "\n".join(f"  docs/{s}" for s in strays))


if __name__ == "__main__":
    main()
