# Contributing to the EDLC site

How to add or change a page. The [README](README.md) covers what the site is, its layout and how it is published.

We edit `src/`, and `make build` renders it into `docs/` with Jinja. Commit both together. Never edit `docs/` by hand:
the next build overwrites it.

## Adding a page

1. Copy the page nearest to the new one, for example `src/pages/tools/ruff/index.html` for a new tool page, into a new
   folder under `src/pages/`. The folder's place sets the page's address and its breadcrumb.
2. Set the `title`, and the `description` for search: two or three plain sentences on what the page covers.
3. Write the content between `{% block content %}` and `{% endblock %}`, from the `<h1>` down. The frame comes from
   `src/templates/base.html`.
4. Add a line to the list in `src/site.toml` to put the page in the sidebar. A folder inside another folder shows under
   its parent.
5. End the page with a `Sources` section that names every file the page's facts came from. A bare path, such as
   `pyproject.toml`, is relative to the miri-py repository, where the site started. For a file in another
   repository, put the repository's name first: `wayfinder: README.md`.
6. Give each `<h2>` a short `id`. `src/static/assets/toc.js` builds the "On this page" list from the headings that have
   one.
7. Link the new page from its section's index page, then run `make build`.

A link in a page's content is relative to that page, `../` per level. `make links` finds the ones that lead nowhere.

## Rules for the content

- Measure before you write. A count comes from running the tool, and a behaviour from the code or the tool's help.
  Write the date the number was measured.
- Tag each claim's status. Use `{{ tag("runs") }}` for what runs today, `{{ tag("proposal") }}`
  for what is written up and not built, and `{{ tag("convention") }}` for a written rule no check
  enforces.
- Name our tools and the standard tools. Name no company, no service repository, no person and no private
  URL or local path. miri-py and the MIRI Standard are public: link them at `https://github.com/miri-whl/miri-py`
  and `https://github.com/miri-whl/miri-standard`.
  The contact address, set in `src/site.toml`, is the one exception. Use that shared address and never a person's own.
- Do not copy what can be generated. `make rules` writes the pages under `src/pages/tools/house-rules/python/` from a house-rules
  release, so edit the rule in miri-py and not the page here. For a new release, change `RULES_TAG` in `make/rules.mk` and run it again.

## Checking a page

`make site` serves the site at `http://localhost:8010/`; pass `PORT=` for another port. `make lint` runs the checks
below, and the push hook runs them again. Turn the hooks on once with `make hooks`.

Every page must pass the free arghos checks. Both run offline and call no model:

```bash
arghos lint --ban-em-dash --each --allow harness docs/<page>/index.html
arghos lint --clarity-only --json docs/<page>/index.html
```

The first must report no findings, and the second must have nothing in the `fail` tier. The second also reports the
comma-tail and clause-chain rates, and both should stay low. `make lint` skips it for the pages under
`docs/tools/house-rules/python/`, because their wording is fixed upstream in miri-py.

Then check that the page works on a phone. Every page must read at 375 pixels wide: tables and
figures sit in a `<div class="scroll">`, so they scroll sideways instead of widening the page.

## Figures

Figures are SVG written inline in the page and drawn as metro maps. Each has a `<title>`, a `<desc>`, `role="img"` and
`class="map"`, and sits in a `<div class="scroll">`. The `viewBox` is 736 units wide. A figure grows with the page and
scrolls on a phone. A return track ends in the arrowhead that `{{ arrowhead() }}` defines. A label takes its size from a class: none for a note, `name` for a station, `area` for a zone, `skill` for a skill or command, `key`
for the legend, with `mid` or `end` to align it. Only coordinates belong in the page.

They draw with classes from `style.css` instead of fixed colours, so they follow the light or dark theme:

- `map-line` is a coloured line, with `rules`, `types`, `tests` or `release` for its colour. Bends are 45 degrees.
- `map-stop` is a station. Make it taller or wider when several lines meet there.
- `map-loop` is a return track that leads back to an earlier step. Add `agent` when the agent does the work.
- `map-zone` shades an area, such as the part that runs on GitHub.
- `map-chip`, `map-axis`, `map-ban` and `map-cross` draw what is not a path: a tool, a chart's axis, a forbidden link
  and a refusal.

## The stylesheet and the logo

`src/static/assets/style.css` starts with one block of custom properties: colours (each a `light-dark()` pair), fonts and
spacing. A rebrand changes that block. Keep all styling there: no `style` attribute and
no `<style>` block in a page. The site follows the reader's light or dark setting until they press the
switch in the header. `src/static/assets/theme.js` then saves the choice and sets `data-theme` on the `<html>` element. Check a new page
in both themes.

Highlight a box with a border on all four sides. The site uses no coloured stripe on one side of
a box and no drop shadow.

`src/static/assets/logo.svg` is the logo: four rounded tiles spelling EDLC, with the letters in Baloo 2 ExtraBold (SIL Open Font
License 1.1). The letters are drawn as outlines, because an image loaded with `<img>` cannot load a web font. Each
tile's colour code spells a word in hex digits, with 1 for I or L and 7 for T:

| Tile | Code | Word |
|---|---|---|
| E | `#E11C17` | elicit |
| D | `#DE7A11` | detail |
| L | `#10ADED` | loaded |
| C | `#1A7E57` | latest |

The letter is white on E and C and ink (`#1D1C2B`) on D and L, whichever reads better on the tile. Every page refers to
the logo by that path, so a new logo replaces that one file and keeps its name.
