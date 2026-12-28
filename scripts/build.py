"""Build the site: render src/pages with Jinja and copy src/static, into docs/.

Everything in docs/ comes from here. Run it with `make build`. It writes only
the files that changed, and it fails on a file in docs/ that has no source.
"""

import sys
import tomllib
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PAGES = SRC / "pages"
STATIC = SRC / "static"
OUT = ROOT / "docs"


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


def lines(text: str) -> list[str]:
    """The lines of a macro's block, without the blank ones."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def rows(text: str, width: int) -> list[list[str]]:
    """The lines of a block, cut into cells at " | ". Every line must have `width` cells."""
    table = [[cell.strip() for cell in line.split(" | ")] for line in lines(text)]
    for row in table:
        if len(row) != width:
            raise ValueError(f"{len(row)} cells where {width} belong: {' | '.join(row)}")
    return table


def render() -> dict[Path, bytes]:
    """Every file the site holds, by its path in docs/."""
    site = tomllib.loads((SRC / "site.toml").read_text())
    # The sources are our own HTML, so nothing is escaped on the way through.
    env = Environment(
        loader=FileSystemLoader([SRC / "templates", PAGES]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters.update(lines=lines, rows=rows)
    macros = env.get_template("macros.html")

    files = {path.relative_to(STATIC): path.read_bytes() for path in STATIC.rglob("*") if path.is_file()}
    for source in sorted(PAGES.rglob("*.html")):
        name = source.relative_to(PAGES)
        here = "" if name.parent == Path() else name.parent.as_posix()
        # A fresh copy of the macros for each page, so figures count from 1.
        pieces = {key: value for key, value in vars(macros.make_module()).items() if not key.startswith("_")}
        page = env.get_template(name.as_posix()).render(
            pieces,
            contact=site["contact"],
            root="../" * len(name.parent.parts),
            nav=sidebar(site["nav"], here),
            crumbs=crumbs(site["nav"], here),
            source=source.relative_to(ROOT).as_posix(),
        )
        # A macro written inside quotes would reach the reader as it is.
        if "{{" in page and "{% raw %}" not in source.read_text():
            at = page.index("{{")
            sys.exit(f"{source.relative_to(ROOT)}: this was not rendered: {page[at:at + 60]}")
        files[name] = page.encode()
    missing = [entry["path"] for entry in site["nav"] if Path(url(entry["path"])) not in files]
    if missing:
        sys.exit(f"src/site.toml lists pages that have no source: {missing}")
    return files


def main() -> None:
    files = render()
    changed = 0
    for name, content in files.items():
        out = OUT / name
        if not out.is_file() or out.read_bytes() != content:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(content)
            changed += 1
    print(f"docs/: {len(files)} files, {changed} changed")
    found = {path.relative_to(OUT) for path in OUT.rglob("*") if path.is_file() and path.name != ".DS_Store"}
    if strays := sorted(found - set(files)):
        sys.exit("These files in docs/ have no source in src/. Delete them:\n" + "\n".join(f"  docs/{s}" for s in strays))


if __name__ == "__main__":
    main()
