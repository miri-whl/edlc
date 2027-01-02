# Contributing to the EDLC site

How to add or change a page. The [README](README.md) covers what the site is, its layout and how it is published.

EDLC is open source, and help is welcome. For a question, a mistake you found or a lesson from your own team, open an
issue. For a large change, open an issue before you start. A maintainer reviews every pull request.

Never put a security problem in a public issue: [SECURITY.md](SECURITY.md) says how to report it privately. Everyone who
takes part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

We edit `src/`, and `make build` renders it into `docs/` with Jinja and Markdown. Commit both together. Never edit
`docs/` by hand: the next build overwrites it.

## Adding a page

1. Copy the page nearest to the new one, for example `src/pages/tools/ruff/index.md` for a new tool page, into a new
   folder under `src/pages/`. The folder's place sets the page's address and its breadcrumb.
2. Set the `title` at the top, and the `description` for search: two or three plain sentences on what the page covers.
   Each stays on one line.
3. Write the rest in Markdown, from the `# Title` down. The paragraph under the title becomes the introduction. The
   frame comes from `src/templates/base.html`.
4. Add a line to the list in `src/site.toml` to put the page in the sidebar. A folder inside another folder shows under
   its parent.
5. End the page with a `Sources` section that names every file the page's facts came from. A bare path, such as
   `pyproject.toml`, is relative to the miri-py repository, where the site started. For a file in another
   repository, put the repository's name first: `wayfinder: README.md`.
6. Each `##` heading gets an id from its words, and `src/static/assets/toc.js` builds the "On this page" list from
   them. To keep an address when the words change, write the id: `## The loop, and what goes in it { #the-loop }`.
7. Link the new page from its section's index page.
8. Add it to the changelog, as the next section shows, then run `make build`.

A link in a page's content is relative to that page, `../` per level. `make links` finds the ones that lead nowhere.

## The changelog and the pills

`src/changes.toml` lists every update to the site, newest first. It makes the Changelog page and decides where the
"New" and "Updated" pills go:

1. Start an `[[update]]` at the top with today's date, or add to today's if there is one.
2. Put each new page's folder in `pages`. The page then gets a pill in the sidebar. The build fails when a Markdown page is in no
   update.
3. Put a page whose content changed enough to read again in `updated`. It gets an "Updated" pill.
4. Write a line in `changes` for each thing a reader would want to know about.
5. For something smaller than a page, such as a new entry or table row, write `{{ new("2026-12-30") }}` or
   `{{ updated("2026-12-30") }}` beside it, with the date of its update.

Only the newest update has pills. When a newer one goes on top, the build drops the old pills, so nobody removes them by
hand. Fixing a typo needs no entry.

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
  release, so edit the rule in miri-py and not the page here. For a new release, change `RULES_TAG` in `make/rules.mk` and run it again. A rule that no release has yet is listed under
  `NEXT` in `scripts/python_rules.py`. The page for `complex-function` there is written by hand.

## Checking a page

CI runs two commands on every pull request, and both must pass:

```bash
make check-docs   # docs/ matches src/
make links        # every link inside the site leads somewhere
```

Stage your changes before `make check-docs`, because it compares the build with what git has staged. Both commands need
Python 3.11 or newer, and the first run installs the rest into `.venv`.

`make site` serves the site at `http://localhost:8010/`; pass `PORT=` for another port. `make lint` runs the checks
below, and the push hook runs them again. Turn the hooks on once with `make hooks`.

Every page must pass the free arghos checks. Both run offline and call no model. arghos is not public yet, so without it
`make lint` skips them, and a maintainer runs them on your branch:

```bash
arghos lint --ban-em-dash --each --allow harness docs/<page>/index.html
arghos lint --clarity-only --json docs/<page>/index.html
```

The first must report no findings, and the second must have nothing in the `fail` tier. The second also reports the
comma-tail and clause-chain rates, and both should stay low. `make lint` skips it for the pages under
`docs/tools/house-rules/python/`, because their wording is fixed upstream in miri-py.

Then check that the page works on a phone. Every page must read at 375 pixels wide. The
`table` and `figure` macros scroll sideways instead of widening the page.

## The macros

`src/templates/macros.html` holds the pieces a page is made of, with a comment on each. Use them for what
Markdown does badly. A block macro reads one thing per line, and a table or an entry puts ` | ` between cells. Markdown
works inside each cell:

```jinja
{% call table("Hook", "What it does") %}
`serena guard` | Refuses a change that goes around [Serena](../mcp/serena/index.html)
`hook stop` | Runs the house rules
{% endcall %}
```

| Macro | What it makes |
|---|---|
| `tag` | A claim's status |
| `new`, `updated` | A pill for what the latest update added or changed |
| `status`, `sources` | The box at the top of a page, and the section that ends it |
| `table`, `entry`, `cards` | A table, a catalogue entry and a grid of cards |
| `figure` | The frame of a figure |
| `line`, `loop`, `stop`, `label`, `note`, `key` | What goes in a figure |

The build stops when a row has the wrong number of cells. A macro inside a quoted argument is not rendered: join it
with `~` instead, as in `entry("Docs " ~ tag("convention"))`.

## Figures

Figures are metro maps, drawn as SVG 736 units wide. A figure grows with the page and scrolls on a phone. Number, ids
and arrowhead come from the macro:

```jinja
{% call figure(110, title="Two steps", desc="A line from edit to check, with a track back.", caption="A failed check sends the change back.") %}
{{ line("rules", "M100 60H300") }}
{{ loop("M300 50V30l-10 -10H110l-10 10V32", agent=true) }}
{{ stop(100, 60) }}{{ label(100, 94, "Edit") }}
{{ stop(300, 60) }}{{ label(300, 94, "Check", "edit hook") }}
{% endcall %}
```

- `title` and `desc` are read out to people who cannot see the figure, so `desc` says what it shows.
- `line` is a coloured line: `rules`, `types`, `tests` or `release`. Bends are 45 degrees.
- `stop` is a station, centred on its line. `lines=2` stretches it over a second line, 16 units below.
- `loop` is a return track to an earlier step. Add `agent=true` when the agent does the work. End it 18 units short of
  the station's edge, to leave room for the arrowhead. A branch that joins another track takes `arrow=false`.
- `label` is a name with its notes and skills under it. `note` is any other text, and `key` is a line of the legend.

The rest is SVG with classes from `style.css`: `map-zone` shades an area, and `map-chip`, `map-axis`, `map-ban` and
`map-cross` draw a tool, a chart's axis, a forbidden link and a refusal. Use no fixed colour, so that a figure follows
the light or dark theme.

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
