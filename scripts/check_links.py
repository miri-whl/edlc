"""Check every link inside docs/: its file exists, and so does the id it names."""

import os
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs"


def main() -> None:
    pages = {path: path.read_text() for path in sorted(OUT.rglob("*.html"))}
    ids = {path: re.findall(r'\bid="([^"]+)"', text) for path, text in pages.items()}
    problems = []
    for page, text in pages.items():
        name = page.relative_to(OUT)
        problems += [f"{name}: the id {i} is used twice" for i in sorted({i for i in ids[page] if ids[page].count(i) > 1})]
        for link in re.findall(r'(?:href|src)="([^"]+)"', text):
            if re.match(r"[a-z]+:", link):
                continue
            target, _, anchor = link.partition("#")
            target = target.partition("?")[0]
            file = Path(os.path.normpath(page.parent / target)) if target else page
            if not file.is_file() or not file.is_relative_to(OUT):
                problems.append(f"{name}: {link} leads to no file")
            elif anchor and anchor not in ids.get(file, []):
                problems.append(f"{name}: {link} names an id the page lacks")
    if problems:
        sys.exit("\n".join(problems))
    print(f"links: {len(pages)} pages, all good")


if __name__ == "__main__":
    main()
