# EDLC: the Enterprise Development Lifecycle

A static HTML site about the patterns and guardrails we use when we write enterprise software with people and
coding agents. To read the site, open `index.html` in a browser straight from this folder. The site has no build step, no framework
and no script. It makes no network request and works offline.

## The layout

```
edlc/
  index.html                 the home page: what EDLC is, and what a guardrail means here
  lifecycle/index.html       where each guardrail runs, from an edit to a release
  guardrails/index.html      the catalogue: each guardrail, the risk it stops, where it runs, its evidence
  patterns/index.html        the code patterns we enforce, and how each is enforced
  testing/index.html         random test order, the test levels, and where tests run
  lessons/index.html         general lessons from audits of our checks
  tools/index.html           how the tools fit together
  tools/<tool>/index.html    one page per tool: miri, house-rules, ast-grep, ruff, mypy,
                             claude-code, arghos, wayfinder
  tools/house-rules/rules/   the rule catalogue, to be generated from the rule files
  assets/style.css           the one stylesheet
  assets/logo.svg            the logo in every page header
```

Every page is one folder with an `index.html`. A new page therefore never changes another page's address.

## Publishing

GitHub Pages serves the site from the root of the `main` branch, with no build step. The empty `.nojekyll` file at
the root tells Pages to serve the files as they are instead of running them through Jekyll. A push to `main`
publishes the change within a minute or two.

## Adding a page

1. Copy the page nearest to the new one in depth, for example `tools/ruff/index.html` for a new tool page.
2. Keep the shell as it is: the `<head>` (with its `viewport` and `claude:search` meta tags), the skip link, the
   header with the logo and the nav, and the footer. Fix the relative paths if the depth changed: `../` per level.
3. Change the `<title>`, the `claude:search` description (two or three plain sentences on what the page covers),
   the breadcrumb, the `<h1>` and the body.
4. End the page with a `Sources` section that names every file the page's facts came from. A bare path, such as
   `pyproject.toml`, is relative to the miri-py repository, where the site started. For a file in another
   repository, put the repository's name first: `wayfinder: README.md`.
5. Link the new page from its section's index page. If it is a new top-level section, add it to the nav in every page:
   the nav block is copied into each page, so search for `<nav aria-label="Sections">` and edit each copy.

## Rules for the content

- Measure before you write. A count comes from running the tool, and a behaviour from the code or the tool's help.
  Write the date the number was measured.
- Tag each claim's status. Use `<span class="tag runs">runs</span>` for what runs today, `<span class="tag proposal">proposal</span>`
  for what is written up and not built, and `<span class="tag convention">convention</span>` for a written rule no check
  enforces.
- Name our tools and the standard tools. Name no company, no service repository, no person and no private
  URL or local path. miri-py and the MIRI Standard are public: link them at `https://github.com/miri-whl/miri-py`
  and `https://github.com/miri-whl/miri-standard`.
- Do not copy what can be generated. The house-rules catalogue will be generated from the rule files; link to it
  instead of describing each rule by hand.

## Checking a page

Every page must pass the free arghos checks. Both run offline and call no model:

```bash
arghos lint --ban-em-dash --each --allow harness <page>/index.html
arghos lint --clarity-only --json <page>/index.html
```

The first must report no findings, and the second must have nothing in the `fail` tier. The second also reports the
comma-tail and clause-chain rates, and both should stay low.

Then check that the page works on a phone. Every page must read at 375 pixels wide: tables sit in a
`<div class="scroll">` so they scroll sideways, and figures scale to the page width.

## Figures

Figures are SVG written inline in the page. Each has a `<title>`, a `<desc>` and `role="img"`. They draw with the
classes in `style.css` (`box`, `strong`, `line`, `muted` and the rest) instead of fixed colours. A figure drawn that way
follows the page's light or dark theme. Keep the `viewBox` about 360 units wide and the text at 11 units or more, and
the figure stays readable on a phone.

## The stylesheet and the logo

`assets/style.css` starts with one block of custom properties: colours (each a `light-dark()` pair), fonts and
spacing. A rebrand changes that block. The site follows the reader's light or dark setting. A viewer can force one theme
with `data-theme="light"` or `data-theme="dark"` on the `<html>` element.

`assets/logo.svg` is the logo: four rounded tiles spelling EDLC, with the letters in Baloo 2 ExtraBold (SIL Open Font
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
